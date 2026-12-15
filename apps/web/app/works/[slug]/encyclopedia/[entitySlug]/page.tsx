import Link from 'next/link';
import { notFound } from 'next/navigation';
import { apiGet, type EntityDetail } from '../../../../../lib/gnlep-api';

export const dynamic = 'force-dynamic';
type PageProps = { params: Promise<{ slug: string; entitySlug: string }> };

export default async function EntityDetailPage({ params }: PageProps) {
  const { slug, entitySlug } = await params;
  const work = encodeURIComponent(slug);
  let entity: EntityDetail | null;
  try {
    entity = await apiGet<EntityDetail>(`/works/${work}/entities/${encodeURIComponent(entitySlug)}`);
  } catch {
    return <main className="site-shell"><nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href={`/works/${work}/encyclopedia`}>作品百科</Link></nav><section className="notice"><h1>百科服務暫時無法使用</h1><p>目前無法連線至正典資料服務，請稍後重新整理。</p></section></main>;
  }
  if (!entity) notFound();

  return <main className="site-shell">
    <nav className="topbar"><Link className="wordmark" href="/">GNLEP</Link><Link href={`/works/${work}/encyclopedia`}>作品百科</Link></nav>
    <header className="page-heading">
      <p className="eyebrow">{entity.entity_type} · CANON ENTRY</p>
      <h1>{entity.canonical_name}</h1>
      {entity.aliases.length > 0 && <p>別名：{entity.aliases.join('、')}</p>}
    </header>
    {Object.keys(entity.profile || {}).length > 0 && <section className="encyclopedia-section"><div className="section-title"><h2>基本資料</h2></div><pre className="fact-value profile-value">{JSON.stringify(entity.profile, null, 2)}</pre></section>}
    <section className="encyclopedia-section">
      <div className="section-title"><h2>正典資料</h2><span>{entity.facts.length} 項已接受事實</span></div>
      {entity.facts.length === 0 ? <div className="notice">目前沒有附帶已接受事實的條目資料。</div>
        : <div className="fact-list">{entity.facts.map((fact, index) => <article className="fact-card" key={fact.id}>
          <p className="eyebrow">FACT {String(index + 1).padStart(2, '0')} · {fact.epistemic}{fact.confidence !== null ? ` · 信心值 ${Math.round(Number(fact.confidence) * 100)}%` : ''}</p>
          <h3>{fact.predicate}</h3>
          <pre className="fact-value">{typeof fact.value === 'string' ? fact.value : JSON.stringify(fact.value, null, 2)}</pre>
          {fact.quote && <blockquote>{fact.quote}<footer>
            原文證據：{fact.chapter_title || `第 ${fact.source_order} 章`}
            {fact.source_order && <Link href={`/works/${work}/read/${fact.source_order}`}>前往章節 →</Link>}
            {fact.chapter_version ? ` · 章節版本 ${fact.chapter_version}` : ''}{fact.start_offset !== null && fact.end_offset !== null ? ` · 原文偏移 [${fact.start_offset}, ${fact.end_offset})` : ''}{fact.quote_sha256 ? ` · 證據 SHA-256 ${fact.quote_sha256}` : ''}
          </footer></blockquote>}
          {!fact.quote && <p className="muted">此事實尚無可顯示的原文證據區段。</p>}
        </article>)}</div>}
    </section>
    <section className="encyclopedia-section">
      <div className="section-title"><h2>關聯實體</h2><span>{entity.relationships.length} 條已接受關係</span></div>
      {entity.relationships.length === 0 ? <div className="notice">尚無已審核的關聯關係。</div>
        : <ul className="relation-list">{entity.relationships.map((relation, index) => <li key={index}>
          <span className="relation-type">{relation.relation_type}</span>
          <Link href={`/works/${work}/encyclopedia/${encodeURIComponent(relation.related_slug)}`}>{relation.related_name}</Link>
          {relation.description && <span className="muted">{relation.description}</span>}
          {relation.relation_start_source_order && <Link className="relation-evidence" href={`/works/${work}/read/${relation.relation_start_source_order}`}>關係起始：{relation.relation_start_chapter_title || `第 ${relation.relation_start_source_order} 章`}</Link>}
          {relation.relation_end_source_order && <Link className="relation-evidence" href={`/works/${work}/read/${relation.relation_end_source_order}`}>關係終止：{relation.relation_end_chapter_title || `第 ${relation.relation_end_source_order} 章`}</Link>}
        </li>)}</ul>}
    </section>
    <footer className="site-footer"><Link href={`/works/${work}/encyclopedia`}>返回百科列表</Link><span>原文證據與 AI 推論分開呈現</span></footer>
  </main>;
}
