export default function HomePage() {
 return <main className="shell">
  <header><span className="brand">GNLEP</span><span>小說解析百科</span></header>
  <section className="hero">
   <p className="eyebrow">GRAND NOVEL LIBRARY & ENCYCLOPEDIA PLATFORM</p>
   <h1>讓每一部小說，<br/>都擁有自己的知識宇宙。</h1>
   <p>完整正文、章節解析、人物百科、世界觀、時間線與知識圖譜。</p>
   <div className="status">平台骨架已啟動 · 動態功能正在建置</div>
  </section>
  <section className="cards">
   <article><h2>小說閱讀</h2><p>保存完整原文與章節版本。</p></article>
   <article><h2>深度百科</h2><p>人物、能力、事件及世界觀彼此連動。</p></article>
   <article><h2>AI 解析</h2><p>每項結論保留原文證據與解析版本。</p></article>
  </section>
  <footer>GNLEP · Phase 1 Foundation</footer>
 </main>;
}
