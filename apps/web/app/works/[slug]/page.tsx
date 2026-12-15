import Link from 'next/link';
import { notFound } from 'next/navigation';
import { apiGet, type ChapterSummary, type WorkSummary } from '../../../lib/gnlep-api';

export const dynamic = 'force-dynamic';

type PageProps = { params: Promise<{ slug: string }> };

export default async function WorkDetailPage({ params }: PageProps) {
  const { slug } = await params;
  const safeSlug = encodeURIComponent(slug);
  const data = await Promise.all([
    apiGet<WorkSummary>(`/works/${safeSlug}`),
    apiGet<{ items: ChapterSummary[] }>(`/works/${safeSlug}/chapters`),
  ]).then(([work, chapterResult]) => ({ work, chapterResult })).catch(() => null);
  if (!data) return <main className="site-shell"><nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href="/works">小說書庫</Link></nav><section className="notice"><h1>作品服務暫時無法使用</h1><p>目前無法連線至作品資料服務，請稍後重新整理。</p></section></main>;
  const { work, chapterResult } = data;
  if (!work) notFound();

  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href="/works">小說書庫</Link></nav>
    <header className="page-heading">
      <p className="eyebrow">WORK · {work.slug}</p>
      <h1>{work.title}</h1>
      <p>{work.author ? `作者：${work.author}` : '作者資料尚未提供'}</p>
      {work.description && <p className="work-description">{work.description}</p>}
    </header>
    <section className="encyclopedia-banner">
      <div><p className="eyebrow">CANON KNOWLEDGE</p><h2>作品百科</h2><p>探索人物、能力、物品、勢力與原文證據。</p></div>
      <div className="hero-actions"><Link className="button button-primary" href={`/works/${safeSlug}/encyclopedia`}>進入百科 →</Link><Link className="button button-secondary" href={`/works/${safeSlug}/timeline`}>事件時間線 →</Link></div>
    </section>
    <section className="chapter-section">
      <div className="section-title"><h2>章節目錄</h2><span>{chapterResult ? `${chapterResult.items.length} 章` : '暫時無法載入'}</span></div>
      {!chapterResult ? <div className="notice">章節服務暫時無法連線，請稍後重試。</div>
        : chapterResult.items.length === 0 ? <div className="notice">本作品尚未建立可公開閱讀的章節。</div>
        : <ol className="chapter-list">
          {chapterResult.items.map(chapter => <li key={chapter.id}>
            <Link href={`/works/${safeSlug}/read/${chapter.source_order}`}>
              <span className="chapter-title">{chapter.title}</span>
              <span className="chapter-meta">{chapter.char_count.toLocaleString('zh-TW')} 字 · 第 {chapter.source_order} 節</span>
            </Link>
          </li>)}
        </ol>}
    </section>
    <footer className="site-footer"><Link href="/works">返回書庫</Link><span>正文以章節版本雜湊驗證</span></footer>
  </main>;
}
