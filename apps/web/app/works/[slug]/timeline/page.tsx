import Link from 'next/link';
import { apiGet, type TimelineItem } from '../../../../../lib/gnlep-api';

export const dynamic = 'force-dynamic';
type PageProps = { params: Promise<{ slug: string }>; searchParams: Promise<{ cursor?: string }> };

export default async function TimelinePage({ params, searchParams }: PageProps) {
  const { slug } = await params;
  const filters = await searchParams;
  const work = encodeURIComponent(slug);
  const cursor = (filters.cursor || '').trim();
  const result = await apiGet<{ items: TimelineItem[]; nextCursor: string | null }>(
    `/works/${work}/timeline?limit=100${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ''}`
  ).catch(() => null);

  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href={`/works/${work}`}>返回作品</Link></nav>
    <header className="page-heading"><p className="eyebrow">CANON EVENT TIMELINE</p><h1>事件時間線</h1><p>依照事件在正文中的首次可追溯章節排序；只顯示已接受的事件與事實，不將推測當成正典。</p></header>
    {!result ? <section className="notice"><h2>時間線服務暫時無法使用</h2><p>請稍後重新整理。</p></section>
      : result.items.length === 0 ? <section className="notice"><h2>目前沒有已審核且有章節定位的事件</h2><p>事件需要有已接受事實及章節錨點，才會出現在時間線。</p></section>
      : <ol className="timeline-list">{result.items.map(item => <li className="timeline-item" key={item.fact_id}>
        <div className="timeline-marker"><span>{item.source_order}</span></div>
        <article className="timeline-card">
          <p className="eyebrow">{item.chapter_title} · {item.epistemic}{item.confidence !== null ? ` · 信心值 ${Math.round(Number(item.confidence) * 100)}%` : ''}</p>
          <h2><Link href={`/works/${work}/encyclopedia/${encodeURIComponent(item.entity_slug)}`}>{item.event_name}</Link></h2>
          <h3>{item.predicate}</h3>
          <pre className="fact-value">{typeof item.value === 'string' ? item.value : JSON.stringify(item.value, null, 2)}</pre>
          {item.quote && <blockquote>{item.quote}<footer>
            <Link href={`/works/${work}/read/${item.source_order}`}>前往原文章節 →</Link>
            {item.start_offset !== null && item.end_offset !== null ? ` · 原文偏移 [${item.start_offset}, ${item.end_offset})` : ''}
            {item.quote_sha256 ? ` · SHA-256 ${item.quote_sha256}` : ''}
          </footer></blockquote>}
        </article>
      </li>)}</ol>}
    {result?.nextCursor && <nav className="pagination"><Link href={`/works/${work}/timeline?${new URLSearchParams({ cursor: result.nextCursor }).toString()}`}>下一頁 →</Link></nav>}
    <footer className="site-footer"><Link href={`/works/${work}`}>返回作品頁</Link><span>時間線按原文證據定位，不推斷未證實的世界時間</span></footer>
  </main>;
}
