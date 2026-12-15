import { Controller, Get, NotFoundException, Param, Query } from '@nestjs/common';
import { DatabaseService } from '../database/database.service';
import { readFile } from 'node:fs/promises';
import * as path from 'node:path';
import { createHash } from 'node:crypto';
import { InternalServerErrorException } from '@nestjs/common';

@Controller('works')
export class WorksController {
  constructor(private readonly db: DatabaseService) {}

  @Get()
  async list(@Query('limit') rawLimit?: string, @Query('cursor') cursor?: string, @Query('q') rawQuery?: string) {
    const limit = Math.min(Math.max(Number(rawLimit || 20), 1), 100);
    const query = (rawQuery || '').trim().slice(0, 120);
    const result = await this.db.query(
      `SELECT id, slug, title, author, description, status, license_status, created_at, updated_at
       FROM works
       WHERE status = 'published' AND license_status = 'authorized'
         AND ($1::text IS NULL OR slug > $1)
         AND ($2::text IS NULL OR title ILIKE '%' || $2 || '%'
              OR COALESCE(author, '') ILIKE '%' || $2 || '%'
              OR COALESCE(description, '') ILIKE '%' || $2 || '%'
              OR slug ILIKE '%' || $2 || '%')
       ORDER BY slug LIMIT $3`,
      [cursor || null, query || null, limit + 1],
    );
    const hasMore = result.rows.length > limit;
    const rows = result.rows.slice(0, limit);
    return { items: rows, nextCursor: hasMore ? rows[rows.length - 1].slug : null };
  }

  @Get(':slug/chapters')
  async listChapters(@Param('slug') slug: string) {
    const result = await this.db.query(
      `SELECT c.id, c.source_order, c.chapter_number_label, c.title,
              cv.char_count, cv.body_sha256
       FROM works w JOIN chapters c ON c.work_id=w.id
       JOIN chapter_versions cv ON cv.id=c.current_version_id
       WHERE w.slug=$1 AND w.status='published' AND w.license_status='authorized'
       ORDER BY c.source_order`,
      [slug],
    );
    return { items: result.rows };
  }

  @Get(':slug/chapters/:sourceOrder/content')
  async chapterContent(@Param('slug') slug: string, @Param('sourceOrder') rawOrder: string) {
    const order = Number(rawOrder);
    if (!Number.isSafeInteger(order) || order < 1) throw new NotFoundException('Chapter not found');
    const result = await this.db.query(
      `SELECT c.id, c.source_order, c.chapter_number_label, c.title,
              cv.body_sha256, cv.body_storage_key, cv.char_count
       FROM works w JOIN chapters c ON c.work_id=w.id
       JOIN chapter_versions cv ON cv.id=c.current_version_id
       WHERE w.slug=$1 AND c.source_order=$2
         AND w.status='published' AND w.license_status='authorized'`,
      [slug, order],
    );
    if (!result.rowCount) throw new NotFoundException('Chapter not found');
    const row = result.rows[0];
    const storageRoot = path.resolve(process.env.STORAGE_ROOT || './var/gnlep-storage');
    const absolute = path.resolve(storageRoot, row.body_storage_key);
    const relative = path.relative(storageRoot, absolute);
    if (relative.startsWith('..') || path.isAbsolute(relative)) throw new InternalServerErrorException('Invalid content storage reference.');
    const body = await readFile(absolute, 'utf8');
    const actualHash = createHash('sha256').update(body, 'utf8').digest('hex');
    if (actualHash !== row.body_sha256) throw new InternalServerErrorException('Stored chapter body hash mismatch.');
    return {
      chapterId: row.id, sourceOrder: row.source_order,
      chapterNumberLabel: row.chapter_number_label, title: row.title,
      body, bodySha256: actualHash, characterCount: Array.from(body).length,
    };
  }

  @Get(':slug')
  async getOne(@Param('slug') slug: string) {
    const result = await this.db.query(
      `SELECT id, slug, title, author, description, status, license_status, created_at, updated_at
       FROM works WHERE slug = $1 AND status = 'published' AND license_status = 'authorized'`,
      [slug],
    );
    if (!result.rowCount) throw new NotFoundException('Work not found');
    return result.rows[0];
  }
}
