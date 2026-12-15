import Link from 'next/link';
import { apiGet, type WorkSummary } from '../../lib/gnlep-api';

export const dynamic = 'force-dynamic';

type WorkList = { items: WorkSummary[]; nextCursor: string | null };

type PageProps = { searchParams: Promise<{ q?: string; cursor?: string }> };

export default async function WorksPage({ searchParams }: PageProps) {
  const params = await searchParams;
  const query = (params.q || '').trim().slice(0, 120);
  const cursor = (params.cursor || '').trim().slice(0, 120);
  const result = await apiGet<WorkList>(`/works?limit=100${query ? `&q=${encodeURIComponent(query)}` : ''}${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ''}`).catch(() => null);
  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><span>小說書庫</span></nav>
    <header className="page-heading">
      <p className="eyebrow">LIBRARY</p>
      <h1>小說書庫</h1>
      <p>只列出已發布且授權狀態確認的作品。</p>
    </header>
    <form className="search-form" action="/works" method="get">
      <label className="sr-only" htmlFor="work-search">搜尋作品名稱、作者或簡介</label>
      <input id="work-search" name="q" type="search" maxLength={120} defaultValue={query} placeholder="搜尋作品名稱、作者或簡介…" />
      <button type="submit">搜尋</button>
      {query && <Link href="/works">清除</Link>}
    </form>
    {!result ? <section className="notice" role="status">
      <h2>目前無法連線到作品服務</h2>
      <p>請確認 API 與資料庫已啟動。系統不會以假資料填充書庫。</p>
    </section> : result.items.length === 0 ? <section className="notice">
      <h2>{query ? '找不到符合條件的作品' : '書庫目前沒有公開作品'}</h2>
      <p>{query ? '請嘗試其他作品名稱、作者或關鍵字。' : '管理員匯入作品並完成授權確認及發布後，作品才會顯示在這裡。'}</p>
    </section> : <section className="work-grid" aria-label="公開作品列表">
      {result.items.map(work => <article className="work-card" key={work.id}>
        <p className="eyebrow">NOVEL · {work.author || '作者未提供'}</p>
        <h2><Link href={`/works/${encodeURIComponent(work.slug)}`}>{work.title}</Link></h2>
        <p>{work.description || '尚未提供作品簡介。'}</p>
        <Link className="text-link" href={`/works/${encodeURIComponent(work.slug)}`}>查看作品與章節 →</Link>
      </article>)}
    </section>}
    {result?.nextCursor && <nav className="pagination" aria-label="作品列表分頁">
      <Link href={`/works?${new URLSearchParams({ ...(query ? { q: query } : {}), cursor: result.nextCursor }).toString()}`}>下一頁 →</Link>
    </nav>}
    <footer className="site-footer"><Link href="/">返回首頁</Link><span>GNLEP · 原文與解析分離保存</span></footer>
  </main>;
}
