import { BadRequestException, Controller, Get, NotFoundException, Param, Query } from '@nestjs/common';
import { DatabaseService } from '../database/database.service';

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

@Controller()
export class EntitiesController {
  constructor(private readonly db: DatabaseService) {}

  @Get('works/:slug/entities')
  async list(
    @Param('slug') slug: string,
    @Query('type') type?: string,
    @Query('q') rawQuery?: string,
    @Query('limit') rawLimit?: string,
    @Query('cursor') cursor?: string,
  ) {
    const limit = Math.min(Math.max(Number(rawLimit || 50), 1), 100);
    const query = (rawQuery || '').trim().slice(0, 120);
    const entityType = (type || '').trim().slice(0, 60);
    const result = await this.db.query(
      `SELECT e.id, e.entity_type, e.canonical_name, e.slug, e.profile
       FROM entities e
       JOIN works w ON w.id=e.work_id
       WHERE w.slug=$1 AND w.status='published' AND w.license_status='authorized'
         AND e.canon_status='accepted'
         AND ($2::text IS NULL OR e.entity_type=$2)
         AND ($3::text IS NULL OR e.canonical_name ILIKE '%' || $3 || '%' OR e.slug ILIKE '%' || $3 || '%'
              OR EXISTS (SELECT 1 FROM entity_aliases ea WHERE ea.entity_id=e.id AND ea.alias ILIKE '%' || $3 || '%'))
         AND ($4::text IS NULL OR e.slug > $4)
       ORDER BY e.slug LIMIT $5`,
      [slug, entityType || null, query || null, cursor || null, limit + 1],
    );
    const hasMore = result.rows.length > limit;
    const items = result.rows.slice(0, limit);
    return { items, nextCursor: hasMore ? items[items.length - 1].slug : null };
  }

  @Get('works/:slug/entities/:entitySlug')
  async detail(@Param('slug') slug: string, @Param('entitySlug') entitySlug: string) {
    const entityResult = await this.db.query(
      `SELECT e.id, e.entity_type, e.canonical_name, e.slug, e.profile, e.created_at, e.updated_at
       FROM entities e JOIN works w ON w.id=e.work_id
       WHERE w.slug=$1 AND e.slug=$2 AND e.canon_status='accepted'
         AND w.status='published' AND w.license_status='authorized'`,
      [slug, entitySlug],
    );
    if (!entityResult.rowCount) throw new NotFoundException('Entity not found');
    const entity = entityResult.rows[0];
    const [aliases, facts, relations] = await Promise.all([
      this.db.query(
        'SELECT alias FROM entity_aliases WHERE entity_id=$1 ORDER BY alias',
        [entity.id],
      ),
      this.db.query(
        `SELECT f.id, f.predicate, f.value, f.epistemic, f.confidence,
                c.source_order, c.chapter_number_label, c.title AS chapter_title,
                ev.id AS evidence_id, ev.start_offset, ev.end_offset, ev.quote, ev.quote_sha256,
                cv.version_no AS chapter_version
         FROM entity_facts f
         LEFT JOIN evidence_spans ev ON ev.fact_id=f.id AND ev.work_id=f.work_id
         LEFT JOIN chapters c ON c.id=ev.chapter_id
         LEFT JOIN chapter_versions cv ON cv.id=ev.chapter_version_id
         WHERE f.entity_id=$1 AND f.review='accepted'
         ORDER BY c.source_order NULLS LAST, ev.start_offset NULLS LAST`,
        [entity.id],
      ),
      this.db.query(
        `SELECT r.relation_type, r.description, r.source_entity_id, r.target_entity_id,
                CASE WHEN r.source_entity_id=$1 THEN target.canonical_name ELSE source.canonical_name END AS related_name,
                CASE WHEN r.source_entity_id=$1 THEN target.slug ELSE source.slug END AS related_slug,
                CASE WHEN r.source_entity_id=$1 THEN target.entity_type ELSE source.entity_type END AS related_type,
                start_chapter.source_order AS relation_start_source_order,
                start_chapter.title AS relation_start_chapter_title,
                end_chapter.source_order AS relation_end_source_order,
                end_chapter.title AS relation_end_chapter_title
         FROM entity_relations r
         JOIN entities source ON source.id=r.source_entity_id AND source.canon_status='accepted'
         JOIN entities target ON target.id=r.target_entity_id AND target.canon_status='accepted'
         JOIN works w ON w.id=r.work_id
         LEFT JOIN chapters start_chapter ON start_chapter.id=r.valid_from_chapter_id
         LEFT JOIN chapters end_chapter ON end_chapter.id=r.valid_to_chapter_id
         WHERE (r.source_entity_id=$1 OR r.target_entity_id=$1)
           AND r.review='accepted' AND w.status='published' AND w.license_status='authorized'
         ORDER BY r.relation_type, related_name`,
        [entity.id],
      ),
    ]);
    return {
      ...entity,
      aliases: aliases.rows.map(row => row.alias),
      facts: facts.rows,
      relationships: relations.rows,
    };
  }

  @Get('entities/:entityId/evidence')
  async evidence(@Param('entityId') entityId: string) {
    if (!UUID_RE.test(entityId)) throw new NotFoundException('Entity not found');
    const result = await this.db.query(
      `SELECT ev.id, ev.evidence_kind, ev.quote, ev.quote_sha256,
              ev.start_offset, ev.end_offset, ev.chapter_version_id,
              c.source_order, c.chapter_number_label, c.title AS chapter_title,
              cv.version_no AS chapter_version
       FROM entities e
       JOIN works w ON w.id=e.work_id
       JOIN entity_facts f ON f.entity_id=e.id AND f.review='accepted'
       JOIN evidence_spans ev ON ev.fact_id=f.id AND ev.work_id=f.work_id
       JOIN chapters c ON c.id=ev.chapter_id
       JOIN chapter_versions cv ON cv.id=ev.chapter_version_id
       WHERE e.id=$1 AND e.canon_status='accepted'
         AND w.status='published' AND w.license_status='authorized'
       ORDER BY c.source_order, ev.start_offset`,
      [entityId],
    );
    if (!result.rowCount) {
      const exists = await this.db.query(
        `SELECT 1 FROM entities e JOIN works w ON w.id=e.work_id
         WHERE e.id=$1 AND e.canon_status='accepted' AND w.status='published' AND w.license_status='authorized'`,
        [entityId],
      );
      if (!exists.rowCount) throw new NotFoundException('Entity not found');
    }
    return { items: result.rows };
  }

  @Get('graph/neighbors/:entityId')
  async neighbors(@Param('entityId') entityId: string) {
    if (!UUID_RE.test(entityId)) throw new NotFoundException('Entity not found');
    const result = await this.db.query(
      `SELECT r.relation_type, r.description,
              CASE WHEN r.source_entity_id=$1 THEN target.id ELSE source.id END AS entity_id,
              CASE WHEN r.source_entity_id=$1 THEN target.canonical_name ELSE source.canonical_name END AS canonical_name,
              CASE WHEN r.source_entity_id=$1 THEN target.slug ELSE source.slug END AS slug,
              CASE WHEN r.source_entity_id=$1 THEN target.entity_type ELSE source.entity_type END AS entity_type
       FROM entity_relations r
       JOIN entities source ON source.id=r.source_entity_id AND source.canon_status='accepted'
       JOIN entities target ON target.id=r.target_entity_id AND target.canon_status='accepted'
       JOIN works w ON w.id=r.work_id
       WHERE (r.source_entity_id=$1 OR r.target_entity_id=$1)
         AND r.review='accepted' AND w.status='published' AND w.license_status='authorized'
       ORDER BY r.relation_type, canonical_name LIMIT 200`,
      [entityId],
    );
    if (!result.rowCount) {
      const exists = await this.db.query(
        `SELECT 1 FROM entities e JOIN works w ON w.id=e.work_id
         WHERE e.id=$1 AND e.canon_status='accepted' AND w.status='published' AND w.license_status='authorized'`,
        [entityId],
      );
      if (!exists.rowCount) throw new NotFoundException('Entity not found');
    }
    return { items: result.rows };
  }
  @Get('works/:slug/timeline')
  async timeline(
    @Param('slug') slug: string,
    @Query('limit') rawLimit?: string,
    @Query('cursor') rawCursor?: string,
  ) {
    const limit = Math.min(Math.max(Number(rawLimit || 50), 1), 100);
    let cursorOrder: number | null = null;
    let cursorSlug: string | null = null;
    let cursorFactId: string | null = null;
    if (rawCursor) {
      try {
        const decoded = Buffer.from(rawCursor, 'base64url').toString('utf8').split('|');
        const order = Number(decoded[0]);
        if (decoded.length !== 3 || !Number.isSafeInteger(order) || order < 0 || !/^[a-z0-9][a-z0-9-]{1,62}$/.test(decoded[1]) || !UUID_RE.test(decoded[2])) {
          throw new Error('invalid cursor');
        }
        cursorOrder = order;
        cursorSlug = decoded[1];
        cursorFactId = decoded[2];
      } catch {
        throw new BadRequestException('Invalid timeline cursor.');
      }
    }
    const result = await this.db.query(
      `SELECT e.id AS entity_id, e.slug AS entity_slug, e.canonical_name AS event_name,
              f.id AS fact_id, f.predicate, f.value, f.epistemic, f.confidence,
              c.source_order, c.chapter_number_label, c.title AS chapter_title,
              ev.quote, ev.quote_sha256, ev.start_offset, ev.end_offset
       FROM works w
       JOIN entities e ON e.work_id=w.id AND e.entity_type='event' AND e.canon_status='accepted'
       JOIN entity_facts f ON f.entity_id=e.id AND f.review='accepted'
       LEFT JOIN LATERAL (
         SELECT span.chapter_id, span.quote, span.quote_sha256, span.start_offset, span.end_offset
         FROM evidence_spans span
         WHERE span.fact_id=f.id AND span.work_id=f.work_id
         ORDER BY span.start_offset
         LIMIT 1
       ) ev ON TRUE
       JOIN chapters c ON c.id=COALESCE(f.valid_from_chapter_id,ev.chapter_id)
       WHERE w.slug=$1 AND w.status='published' AND w.license_status='authorized'
         AND ($2::int IS NULL OR (c.source_order,e.slug,f.id) > ($2::int,$3::text,$4::uuid))
       ORDER BY c.source_order,e.slug,f.id
       LIMIT $5`,
      [slug, cursorOrder, cursorSlug, cursorFactId, limit + 1],
    );
    const hasMore = result.rows.length > limit;
    const items = result.rows.slice(0, limit);
    const last = items[items.length - 1];
    const nextCursor = hasMore && last
      ? Buffer.from(`${last.source_order}|${last.entity_slug}|${last.fact_id}`, 'utf8').toString('base64url')
      : null;
    return { items, nextCursor };
  }

}
