const API_BASE = (process.env.GNLEP_API_URL || 'http://localhost:3001/api/v1').replace(/\/$/, '');

export class ApiUnavailableError extends Error {
  constructor(message = 'GNLEP API is unavailable') {
    super(message);
    this.name = 'ApiUnavailableError';
  }
}

export type WorkSummary = {
  id: string;
  slug: string;
  title: string;
  author: string | null;
  description: string | null;
  status: string;
  license_status: string;
  created_at: string;
  updated_at: string;
};

export type ChapterSummary = {
  id: string;
  source_order: number;
  chapter_number_label: string | null;
  title: string;
  char_count: number;
  body_sha256: string;
};

export type ChapterContent = {
  chapterId: string;
  sourceOrder: number;
  chapterNumberLabel: string | null;
  title: string;
  body: string;
  bodySha256: string;
  characterCount: number;
};

export async function apiGet<T>(path: string): Promise<T | null> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      cache: 'no-store',
      signal: AbortSignal.timeout(8000),
    });
  } catch {
    throw new ApiUnavailableError();
  }
  if (response.status === 404) return null;
  if (!response.ok) throw new ApiUnavailableError(`GNLEP API returned HTTP ${response.status}`);
  try {
    return await response.json() as T;
  } catch {
    throw new ApiUnavailableError('GNLEP API returned invalid JSON');
  }
}

export type EntitySummary = {
  id: string;
  entity_type: string;
  canonical_name: string;
  slug: string;
  profile: Record<string, unknown>;
};

export type EntityFact = {
  id: string;
  predicate: string;
  value: unknown;
  epistemic: string;
  confidence: number | string | null;
  source_order: number | null;
  chapter_number_label: string | null;
  chapter_title: string | null;
  evidence_id: string | null;
  start_offset: number | null;
  end_offset: number | null;
  quote: string | null;
  quote_sha256: string | null;
  chapter_version: number | null;
};

export type EntityRelationship = {
  relation_type: string;
  description: string;
  source_entity_id: string;
  target_entity_id: string;
  related_name: string;
  related_slug: string;
  related_type: string;
  relation_start_source_order: number | null;
  relation_start_chapter_title: string | null;
  relation_end_source_order: number | null;
  relation_end_chapter_title: string | null;
};

export type EntityDetail = EntitySummary & {
  created_at: string;
  updated_at: string;
  aliases: string[];
  facts: EntityFact[];
  relationships: EntityRelationship[];
};

export type TimelineItem = {
  entity_id: string;
  entity_slug: string;
  event_name: string;
  fact_id: string;
  predicate: string;
  value: unknown;
  epistemic: string;
  confidence: number | string | null;
  source_order: number;
  chapter_number_label: string | null;
  chapter_title: string;
  quote: string | null;
  quote_sha256: string | null;
  start_offset: number | null;
  end_offset: number | null;
};
