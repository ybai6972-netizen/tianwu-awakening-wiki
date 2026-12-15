import {
  BadRequestException, ConflictException, Injectable, PayloadTooLargeException,
} from '@nestjs/common';
import { createHash } from 'node:crypto';
import { mkdir, rm, writeFile } from 'node:fs/promises';
import * as path from 'node:path';
import { DatabaseService } from '../database/database.service';

type ChapterPart = { sourceOrder: number; numberLabel: string | null; title: string; body: string };

@Injectable()
export class ImportsService {
  constructor(private readonly db: DatabaseService) {}

  private parseTxt(source: string): ChapterPart[] {
    const heading = /^(第[0-9０-９一二三四五六七八九十百千萬万零〇两兩]+章[^\r\n]*|Chapter\s+\d+[^\r\n]*)\r?$/gm;
    const matches = [...source.matchAll(heading)];
    if (!matches.length) {
      if (!source.trim()) throw new BadRequestException('TXT file is empty.');
      return [{ sourceOrder: 1, numberLabel: null, title: '全文', body: source }];
    }
    const parts: ChapterPart[] = [];
    for (let i = 0; i < matches.length; i++) {
      const match = matches[i];
      const startAfterHeading = (match.index ?? 0) + match[0].length;
      const bodyStart = source.startsWith('\r\n', startAfterHeading) ? startAfterHeading + 2
        : source.startsWith('\n', startAfterHeading) ? startAfterHeading + 1 : startAfterHeading;
      const end = i + 1 < matches.length ? (matches[i + 1].index ?? source.length) : source.length;
      const title = match[0].trim();
      const number = title.match(/^第([0-9０-９一二三四五六七八九十百千萬万零〇两兩]+)/)?.[1] ?? title.match(/^Chapter\s+(\d+)/i)?.[1] ?? null;
      parts.push({
        sourceOrder: i + 1,
        numberLabel: number,
        title,
        body: (i === 0 ? source.slice(0, match.index ?? 0) : '') + source.slice(bodyStart, end),
      });
    }
    return parts;
  }

  async importTxt(file: Express.Multer.File, idempotencyKey?: string, rawSlug?: string, rawTitle?: string) {
    if (!idempotencyKey || idempotencyKey.length > 200) {
      throw new BadRequestException('Idempotency-Key header is required (max 200 characters).');
    }
    if (!file.originalname.toLowerCase().endsWith('.txt')) {
      throw new BadRequestException('Only UTF-8 TXT imports are enabled in this first importer version.');
    }
    if (!file.size || file.size > 100 * 1024 * 1024) throw new PayloadTooLargeException('TXT file must be between 1 byte and 100 MB.');
    if (file.buffer.includes(0)) throw new BadRequestException('Binary content is not accepted as TXT.');
    let source: string;
    try {
      source = new TextDecoder('utf-8', { fatal: true }).decode(file.buffer).replace(/^\uFEFF/, '');
    } catch {
      throw new BadRequestException('TXT must be valid UTF-8. Original upload has not been imported.');
    }
    const chapters = this.parseTxt(source);
    if (chapters.length > 50000) throw new BadRequestException('Chapter count exceeds the 50,000 chapter import limit.');
    const sourceHash = createHash('sha256').update(file.buffer).digest('hex');
    const existingJob = await this.db.query(
      'SELECT id, package_sha256, status, report FROM import_jobs WHERE idempotency_key=$1',
      [idempotencyKey],
    );
    if (existingJob.rowCount) {
      const existing = existingJob.rows[0];
      if (existing.package_sha256 !== sourceHash) throw new ConflictException('Idempotency key was already used for a different source file.');
      return { replay: true, jobId: existing.id, status: existing.status, report: existing.report };
    }
    const slug = String(rawSlug || '').trim();
    const title = String(rawTitle || '').trim();
    if (!/^[a-z0-9][a-z0-9-]{1,62}$/.test(slug)) throw new BadRequestException('A valid work slug is required.');
    if (!title || title.length > 300) throw new BadRequestException('A work title is required (max 300 characters).');

    const duplicateWork = await this.db.query('SELECT id FROM works WHERE slug=$1', [slug]);
    if (duplicateWork.rowCount) throw new ConflictException('Work slug already exists. Import a new source version through the update workflow.');
    const storageRoot = path.resolve(process.env.STORAGE_ROOT || './var/gnlep-storage');
    const workRoot = path.join(storageRoot, slug);
    const createdPaths: string[] = [];
    const sourceKey = path.join(slug, 'source', sourceHash + '.txt');
    await mkdir(path.join(workRoot, 'source'), { recursive: true });
    try {
      await writeFile(path.join(storageRoot, sourceKey), file.buffer, { flag: 'wx' });
      createdPaths.push(path.join(storageRoot, sourceKey));
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== 'EEXIST') throw error;
    }

    const client = await this.db.pool.connect();
    try {
      await client.query('BEGIN');
      const duplicate = await client.query('SELECT id FROM works WHERE slug=$1', [slug]);
      if (duplicate.rowCount) throw new ConflictException('Work slug already exists. Import a new source version through the update workflow.');
      const work = await client.query(
        `INSERT INTO works(slug,title,status,license_status,source_metadata)
         VALUES($1,$2,'draft','unknown',$3::jsonb) RETURNING id`,
        [slug, title, JSON.stringify({ import_type: 'txt', source_sha256: sourceHash, source_filename: file.originalname })],
      );
      const workId = work.rows[0].id;
      const report = { chapters: chapters.length, source_sha256: sourceHash, source_order_preserved: true, publication: 'draft', warnings: ['TXT parser v1 only recognizes explicit chapter heading lines; review import report before publishing.'] };
      const job = await client.query(
        `INSERT INTO import_jobs(work_id,idempotency_key,package_sha256,status,report)
         VALUES($1,$2,$3,'succeeded',$4::jsonb) RETURNING id`,
        [workId, idempotencyKey, sourceHash, JSON.stringify(report)],
      );
      await client.query(
        `INSERT INTO source_files(work_id,original_filename,media_type,file_size_bytes,sha256,storage_key)
         VALUES($1,$2,$3,$4,$5,$6)`,
        [workId, file.originalname, file.mimetype || 'text/plain', file.size, sourceHash, sourceKey],
      );
      for (const part of chapters) {
        const chapter = await client.query(
          `INSERT INTO chapters(work_id,source_order,chapter_number_label,title)
           VALUES($1,$2,$3,$4) RETURNING id`,
          [workId, part.sourceOrder, part.numberLabel, part.title],
        );
        const chapterId = chapter.rows[0].id;
        const body = part.body;
        const bodyBuffer = Buffer.from(body, 'utf8');
        const bodyHash = createHash('sha256').update(bodyBuffer).digest('hex');
        const relativeKey = path.join(slug, 'chapters', String(part.sourceOrder).padStart(6, '0'), bodyHash + '.txt');
        const absolute = path.join(storageRoot, relativeKey);
        await mkdir(path.dirname(absolute), { recursive: true });
        await writeFile(absolute, bodyBuffer, { flag: 'wx' }).then(() => createdPaths.push(absolute)).catch(error => {
          if ((error as NodeJS.ErrnoException).code !== 'EEXIST') throw error;
        });
        const version = await client.query(
          `INSERT INTO chapter_versions(work_id,chapter_id,version_no,body_sha256,body_storage_key,char_count,byte_count,source_metadata)
           VALUES($1,$2,1,$3,$4,$5,$6,$7::jsonb) RETURNING id`,
          [workId, chapterId, bodyHash, relativeKey, Array.from(body).length, bodyBuffer.length, JSON.stringify({ source_order: part.sourceOrder })],
        );
        await client.query('UPDATE chapters SET current_version_id=$1 WHERE id=$2', [version.rows[0].id, chapterId]);
      }
      await client.query('COMMIT');
      return { replay: false, jobId: job.rows[0].id, workId, workSlug: slug, status: 'succeeded', publication: 'draft', sourceFile: { filename: file.originalname, sizeBytes: file.size, sha256: sourceHash }, chapterCount: chapters.length, warnings: report.warnings };
    } catch (error) {
      await client.query('ROLLBACK').catch(() => undefined);
      await Promise.all(createdPaths.map(filePath => rm(filePath, { force: true }).catch(() => undefined)));
      throw error;
    } finally {
      client.release();
    }
  }
}
