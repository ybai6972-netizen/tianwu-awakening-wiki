import Link from 'next/link';
import { apiGet, type EntitySummary } from '../../../../lib/gnlep-api';

export const dynamic = 'force-dynamic';
type PageProps = { params: Promise<{ slug: string }>; searchParams: Promise<{ q?: string; type?: string; cursor?: string }> };

export default async function EncyclopediaPage({ params, searchParams }: PageProps) {
  const { slug } = await params;
  const filters = await searchParams;
  const q = (filters.q || '').trim().slice(0, 120);
  const type = (filters.type || '').trim().slice(0, 60);
  const cursor = (filters.cursor || '').trim().slice(0, 120);
  const work = encodeURIComponent(slug);
  const query = new URLSearchParams({ limit: '100' });
  if (q) query.set('q', q);
  if (type) query.set('type', type);
  if (cursor) query.set('cursor', cursor);
  const result = await apiGet<{ items: EntitySummary[]; nextCursor: string | null }>(`/works/${work}/entities?${query.toString()}`).catch(() => null);

  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href={`/works/${work}`}>返回作品</Link></nav>
    <header className="page-heading"><p className="eyebrow">CANON ENCYCLOPEDIA</p><h1>作品百科</h1><p>只顯示已審核接受的正典實體；候選資料與未審核推論不會混入公開百科。</p></header>
    <form className="search-form" action={`/works/${work}/encyclopedia`} method="get">
      <label className="sr-only" htmlFor="entity-search">搜尋人物或實體</label>
      <input id="entity-search" name="q" type="search" maxLength={120} defaultValue={q} placeholder="搜尋名稱或別名…" />
      <label className="sr-only" htmlFor="entity-type">實體類型</label>
      <select id="entity-type" name="type" defaultValue={type}><option value="">全部類型</option><option value="character">人物</option><option value="ability">能力</option><option value="item">物品</option><option value="faction">勢力</option><option value="location">地點</option><option value="event">事件</option></select>
      <button type="submit">篩選</button>
    </form>
    {!result ? <section className="notice"><h2>百科服務暫時無法使用</h2><p>請確認 API 與資料庫已啟動。</p></section>
      : result.items.length === 0 ? <section className="notice"><h2>目前沒有符合條件的已審核條目</h2><p>只有經過審核的正典實體會公開顯示。</p></section>
      : <section className="entity-grid">{result.items.map(entity => <article className="entity-card" key={entity.id}>
        <p className="eyebrow">{entity.entity_type}</p><h2><Link href={`/works/${work}/encyclopedia/${encodeURIComponent(entity.slug)}`}>{entity.canonical_name}</Link></h2>
        <Link className="text-link" href={`/works/${work}/encyclopedia/${encodeURIComponent(entity.slug)}`}>查看完整條目 →</Link>
      </article>)}</section>}
    {result?.nextCursor && <nav className="pagination" aria-label="百科列表分頁"><Link href={`/works/${work}/encyclopedia?${new URLSearchParams({ ...(q ? { q } : {}), ...(type ? { type } : {}), cursor: result.nextCursor }).toString()}`}>下一頁 →</Link></nav>}
    <footer className="site-footer"><Link href={`/works/${work}`}>返回作品頁</Link><span>正典條目必須經過審核</span></footer>
  </main>;
}
