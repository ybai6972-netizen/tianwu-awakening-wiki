import Link from "next/link";
import { notFound } from "next/navigation";
import { apiGet } from "../../../lib/api";

export const dynamic = "force-dynamic";

type Work = { slug: string; title: string; description: string | null; chapterCount: number; encyclopediaEntryCount: number };
type Chapter = { id: string; ordinal: number; chapterKey: string; title: string; charCount: number };
type ChapterPage = { items: Chapter[]; nextAfter: number | null };

export default async function WorkPage({ params }: { params: { slug: string } }) {
  let work: Work;
  let chapters: ChapterPage;
  try {
    [work, chapters] = await Promise.all([
      apiGet<Work>(`/works/${encodeURIComponent(params.slug)}`),
      apiGet<ChapterPage>(`/works/${encodeURIComponent(params.slug)}/chapters?limit=100`)
    ]);
  } catch (error) {
    if (error instanceof Error && error.message === "NOT_FOUND") notFound();
    return <main className="shell content-shell"><div className="notice-card"><h1>作品服務暫時無法使用</h1><p>請稍後再試，或確認 API 服務連線設定。</p><Link href="/library">返回書庫</Link></div></main>;
  }

  return (
    <main className="shell content-shell">
      <header className="site-header"><Link className="brand-lockup" href="/"><span className="brand">GNLEP</span><span className="brand-subtitle">小說解析百科</span></Link><nav className="desktop-nav"><Link href="/library">小說書庫</Link></nav></header>
      <nav className="breadcrumbs" aria-label="麵包屑"><Link href="/library">小說書庫</Link><span>/</span><span>{work.title}</span></nav>
      <section className="page-heading"><p className="eyebrow">NOVEL OVERVIEW</p><h1>{work.title}</h1><p>{work.description || "尚未提供作品簡介。"}</p><div className="work-meta"><span>{work.chapterCount} 章</span><span>{work.encyclopediaEntryCount} 個百科條目</span></div></section>
      <section className="reader-index"><div className="section-heading"><p className="eyebrow">TABLE OF CONTENTS</p><h2>章節目錄</h2></div>
        {chapters.items.length ? <ol>{chapters.items.map(chapter => <li key={chapter.id}><Link href={`/works/${encodeURIComponent(work.slug)}/chapters/${chapter.ordinal}`}><span>{chapter.title}</span><small>{chapter.charCount.toLocaleString("zh-TW")} 字</small></Link></li>)}</ol> : <div className="notice-card"><p>目前沒有可公開閱讀的章節。</p></div>}
        {chapters.nextAfter !== null && <p className="muted-note">本頁先顯示前 100 章，後續章節分頁功能會在下一階段接續完成。</p>}
      </section>
    </main>
  );
}
