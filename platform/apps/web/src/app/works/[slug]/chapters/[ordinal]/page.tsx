import Link from "next/link";
import { notFound } from "next/navigation";
import { apiGet } from "../../../../../lib/api";

export const dynamic = "force-dynamic";

type ChapterResponse = {
  work: { slug: string; title: string; chapterCount: number };
  chapter: { ordinal: number; title: string; body: string; charCount: number; sourceSha256: string; createdAt: string };
};

export default async function ChapterReaderPage({
  params
}: {
  params: { slug: string; ordinal: string };
}) {
  let data: ChapterResponse;
  try {
    data = await apiGet<ChapterResponse>(`/works/${encodeURIComponent(params.slug)}/chapters/${encodeURIComponent(params.ordinal)}`);
  } catch (error) {
    if (error instanceof Error && error.message === "NOT_FOUND") notFound();
    return <main className="shell content-shell"><div className="notice-card"><h1>正文暫時無法載入</h1><p>請稍後再試，或確認 API 服務連線設定。</p><Link href={`/works/${encodeURIComponent(params.slug)}`}>返回作品目錄</Link></div></main>;
  }
  const ordinal = data.chapter.ordinal;
  return (
    <main className="shell content-shell reader-shell">
      <header className="site-header"><Link className="brand-lockup" href="/"><span className="brand">GNLEP</span><span className="brand-subtitle">小說解析百科</span></Link><nav className="desktop-nav"><Link href="/library">小說書庫</Link><Link href={`/works/${encodeURIComponent(data.work.slug)}`}>章節目錄</Link></nav></header>
      <nav className="breadcrumbs" aria-label="麵包屑"><Link href="/library">小說書庫</Link><span>/</span><Link href={`/works/${encodeURIComponent(data.work.slug)}`}>{data.work.title}</Link><span>/</span><span>{data.chapter.title}</span></nav>
      <article className="chapter-reader">
        <header><p className="eyebrow">CHAPTER {ordinal}</p><h1>{data.chapter.title}</h1><p className="muted-note">{data.chapter.charCount.toLocaleString("zh-TW")} 字 · 原文版本雜湊已保存</p></header>
        <div className="chapter-body">{data.chapter.body}</div>
        <footer className="reader-footer">
          {ordinal > 1 ? <Link className="reader-button" href={`/works/${encodeURIComponent(data.work.slug)}/chapters/${ordinal - 1}`}>上一章</Link> : <span />}
          <Link className="reader-button secondary" href={`/works/${encodeURIComponent(data.work.slug)}`}>章節目錄</Link>
          {ordinal < data.work.chapterCount ? <Link className="reader-button" href={`/works/${encodeURIComponent(data.work.slug)}/chapters/${ordinal + 1}`}>下一章</Link> : <span />}
        </footer>
      </article>
    </main>
  );
}
