import Link from 'next/link';
import { notFound } from 'next/navigation';
import { apiGet, type ChapterContent, type ChapterSummary } from '../../../../../lib/gnlep-api';

export const dynamic = 'force-dynamic';

type PageProps = { params: Promise<{ slug: string; sourceOrder: string }> };

export default async function ChapterReaderPage({ params }: PageProps) {
  const { slug, sourceOrder } = await params;
  const order = Number(sourceOrder);
  if (!Number.isSafeInteger(order) || order < 1) notFound();
  const safeSlug = encodeURIComponent(slug);
  const data = await Promise.all([
    apiGet<ChapterContent>(`/works/${safeSlug}/chapters/${order}/content`),
    apiGet<{ items: ChapterSummary[] }>(`/works/${safeSlug}/chapters`),
  ]).then(([chapter, list]) => ({ chapter, list })).catch(() => null);
  if (!data) return <main className="reader-shell"><nav className="reader-nav"><Link className="wordmark" href="/">GNLEP</Link><Link href={`/works/${safeSlug}`}>返回作品目錄</Link></nav><section className="notice"><h1>閱讀服務暫時無法使用</h1><p>目前無法連線至正文資料服務，請稍後重新整理。</p></section></main>;
  const { chapter, list } = data;
  if (!chapter) notFound();
  const chapters = list?.items ?? [];
  const index = chapters.findIndex(item => item.source_order === order);
  const previous = index > 0 ? chapters[index - 1] : null;
  const next = index >= 0 && index < chapters.length - 1 ? chapters[index + 1] : null;

  return <main className="reader-shell">
    <nav className="reader-nav">
      <Link className="wordmark" href="/">GNLEP</Link>
      <Link href={`/works/${safeSlug}`}>返回作品目錄</Link>
    </nav>
    <article className="reader-article">
      <p className="eyebrow">CHAPTER {chapter.sourceOrder}</p>
      <h1>{chapter.title}</h1>
      <div className="reader-meta">{chapter.characterCount.toLocaleString('zh-TW')} 字 · 正文 SHA-256：<code>{chapter.bodySha256}</code></div>
      <div className="reader-body">{chapter.body}</div>
      <nav className="chapter-pagination" aria-label="章節導覽">
        {previous ? <Link href={`/works/${safeSlug}/read/${previous.source_order}`}>← 上一章：{previous.title}</Link> : <span />}
        {next ? <Link href={`/works/${safeSlug}/read/${next.source_order}`}>下一章：{next.title} →</Link> : <Link href={`/works/${safeSlug}`}>返回作品頁 →</Link>}
      </nav>
    </article>
  </main>;
}
