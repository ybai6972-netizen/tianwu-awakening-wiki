import { Controller, Get, NotFoundException, Param, Query } from '@nestjs/common';
import { DatabaseService } from '../database/database.service';

@Controller('works')
export class WorksController {
  constructor(private readonly db: DatabaseService) {}

  @Get()
  async list(@Query('limit') rawLimit?: string, @Query('cursor') cursor?: string) {
    const limit = Math.min(Math.max(Number(rawLimit || 20), 1), 100);
    const result = await this.db.query(
      `SELECT id, slug, title, author, description, status, license_status, created_at, updated_at
       FROM works WHERE status = 'published' AND ($1::text IS NULL OR slug > $1)
       ORDER BY slug LIMIT $2`,
      [cursor || null, limit + 1],
    );
    const hasMore = result.rows.length > limit;
    const rows = result.rows.slice(0, limit);
    return { items: rows, nextCursor: hasMore ? rows[rows.length - 1].slug : null };
  }

  @Get(':slug')
  async getOne(@Param('slug') slug: string) {
    const result = await this.db.query(
      `SELECT id, slug, title, author, description, status, license_status, created_at, updated_at
       FROM works WHERE slug = $1 AND status = 'published'`,
      [slug],
    );
    if (!result.rowCount) throw new NotFoundException('Work not found');
    return result.rows[0];
  }
}
