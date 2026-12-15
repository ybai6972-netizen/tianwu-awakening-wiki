import Link from 'next/link';

export default function NotFound() {
  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href="/works">小說書庫</Link></nav>
    <section className="page-heading"><p className="eyebrow">404 · NOT FOUND</p><h1>找不到這個頁面</h1><p>作品或章節不存在、尚未公開，或目前沒有可讀取的內容。</p><Link className="text-link" href="/works">返回小說書庫 →</Link></section>
  </main>;
}
