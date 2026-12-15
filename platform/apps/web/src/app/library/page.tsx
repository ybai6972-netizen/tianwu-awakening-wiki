import Link from "next/link";
import { apiGet } from "../../lib/api";

export const dynamic = "force-dynamic";

type Work = {
  id: string; slug: string; title: string; description: string | null;
  chapterCount: number; encyclopediaEntryCount: number;
};
type WorkPage = { items: Work[]; nextCursor: string | null };

export default async function LibraryPage({
  searchParams
}: {
  searchParams?: { q?: string };
}) {
  const q = searchParams?.q?.trim() ?? "";
  let data: WorkPage | null = null;
  let unavailable = false;
  try {
    data = await apiGet<WorkPage>(`/works?limit=50${q ? `&q=${encodeURIComponent(q)}` : ""}`);
  } catch {
    unavailable = true;
  }

  return (
    <main className="shell content-shell">
      <header className="site-header">
        <Link className="brand-lockup" href="/"><span className="brand">GNLEP</span><span className="brand-subtitle">小說解析百科</span></Link>
        <nav className="desktop-nav" aria-label="主要導覽"><Link href="/">首頁</Link><Link href="/library">小說書庫</Link></nav>
      </header>
      <section className="page-heading">
        <p className="eyebrow">NOVEL LIBRARY</p>
        <h1>小說書庫</h1>
        <p>只列出已正式公開的作品。草稿與未發布內容不會出現在公開書庫。</p>
      </section>
      <form className="library-search" action="/library" method="get">
        <label htmlFor="library-q">搜尋作品名稱或簡介</label>
        <div><input id="library-q" name="q" defaultValue={q} placeholder="輸入小說名稱或關鍵字" /><button type="submit">搜尋</button></div>
      </form>
      {unavailable ? (
        <div className="notice-card" role="status">
          <h2>書庫服務尚未連線</h2>
          <p>前端頁面已接上正式書庫 API，但目前無法連到 GNLEP API。請確認部署環境的 GNLEP_API_URL 設定及 API 服務狀態。</p>
        </div>
      ) : data?.items.length ? (
        <section className="work-grid" aria-label="已公開小說">
          {data.items.map((work) => (
            <article className="work-card" key={work.id}>
              <p className="eyebrow">PUBLISHED WORK</p>
              <h2><Link href={`/works/${encodeURIComponent(work.slug)}`}>{work.title}</Link></h2>
              <p>{work.description || "尚未提供作品簡介。"}</p>
              <div className="work-meta"><span>{work.chapterCount} 章</span><span>{work.encyclopediaEntryCount} 個百科條目</span></div>
            </article>
          ))}
        </section>
      ) : (
        <div className="notice-card"><h2>{q ? "找不到符合條件的作品" : "目前尚無公開作品"}</h2><p>作品匯入後仍需經審核並發布，才會顯示在公開書庫。</p></div>
      )}
    </main>
  );
}
