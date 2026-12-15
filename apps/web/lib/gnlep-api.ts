const API_BASE = (process.env.GNLEP_API_URL || 'http://localhost:3001/api/v1').replace(/\/$/, '');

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
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      cache: 'no-store',
      signal: AbortSignal.timeout(8000),
    });
    if (!response.ok) return null;
    return await response.json() as T;
  } catch {
    return null;
  }
}
