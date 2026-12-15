import Link from 'next/link';
import { apiGet, type WorkSummary } from '../lib/gnlep-api';

export const dynamic = 'force-dynamic';

export default async function HomePage() {
  const works = await apiGet<{ items: WorkSummary[]; nextCursor: string | null }>('/works?limit=6').catch(() => null);
  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><div className="nav-links"><Link href="/works">小說書庫</Link></div></nav>
    <section className="hero-panel">
      <p className="eyebrow">GRAND NOVEL LIBRARY &amp; ENCYCLOPEDIA PLATFORM</p>
      <h1>讓每一部小說，<br/>都擁有自己的知識宇宙。</h1>
      <p className="hero-copy">完整正文、章節版本、人物百科、世界觀與原文證據，建立可追溯、可持續擴充的小說知識平台。</p>
      <div className="hero-actions"><Link className="button button-primary" href="/works">探索小說書庫</Link><span className="service-indicator"><i className={works ? 'dot dot-online' : 'dot'} />{works ? '作品 API 已連線' : '作品 API 尚未連線'}</span></div>
    </section>
    <section className="feature-grid">
      <article><span className="feature-number">01</span><h2>完整正文</h2><p>保留原始來源、章節順序與不可覆寫的正文版本。</p></article>
      <article><span className="feature-number">02</span><h2>知識百科</h2><p>人物、能力、物品、勢力、地點與事件建立關聯。</p></article>
      <article><span className="feature-number">03</span><h2>證據追溯</h2><p>分析結論連回具體章節與原文位置，區分原文與推論。</p></article>
    </section>
    <section className="home-library">
      <div className="section-title"><div><p className="eyebrow">DISCOVER</p><h2>最近可閱讀作品</h2></div><Link className="text-link" href="/works">查看全部 →</Link></div>
      {!works ? <div className="notice">目前無法連線到作品服務。啟動 API 與資料庫後，這裡會顯示已發布且授權確認的作品。</div>
        : works.items.length === 0 ? <div className="notice">目前沒有已發布的公開作品。匯入作品不代表自動公開；必須完成授權確認及發布程序。</div>
        : <div className="work-grid">{works.items.map(work => <article className="work-card" key={work.id}>
          <p className="eyebrow">{work.author || '作者未提供'}</p><h3><Link href={`/works/${encodeURIComponent(work.slug)}`}>{work.title}</Link></h3>
          <p>{work.description || '尚未提供作品簡介。'}</p><Link className="text-link" href={`/works/${encodeURIComponent(work.slug)}`}>閱讀作品 →</Link>
        </article>)}</div>}
    </section>
    <footer className="site-footer"><span>GNLEP · 小說閱讀與知識管理平台</span><span>原文、解析與版本紀錄分離保存</span></footer>
  </main>;
}
