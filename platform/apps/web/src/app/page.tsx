import { SystemHealth } from "../components/system-health";

const capabilities = [
  { title: "版本化 TXT 匯入", status: "已實作", detail: "UTF-8 原文匯入、章節切分、SHA-256 校驗、來源版本與章節快照保存，支援冪等重試。" },
  { title: "資料保存基礎", status: "已實作", detail: "PostgreSQL 保存作品、來源檔案、章節版本、匯入工作及後續百科分析所需的關聯資料模型。" },
  { title: "服務健康檢查", status: "已實作", detail: "即時檢查 API、PostgreSQL 與 Redis 狀態；連線失敗會明確顯示，不以假資料代替。" },
  { title: "完整閱讀與百科", status: "開發中", detail: "閱讀器、人物百科、時間線、伏筆、知識圖譜及搜尋介面尚未完成，不會提前標示為可用。" },
  { title: "Skill 與 AI 解析", status: "規劃中", detail: "將建立可驗證、可追溯、可回滾的 Skill 匯入及有原文證據的解析流程。" },
  { title: "帳號與權限", status: "待建置", detail: "正式會員登入、RBAC、管理後台及跨裝置個人資料同步仍需完成。" }
];

export default function HomePage() {
  return (
    <main className="shell">
      <header className="site-header">
        <a className="brand-lockup" href="#top" aria-label="GNLEP 首頁">
          <span className="brand">GNLEP</span>
          <span className="brand-subtitle">小說解析百科</span>
        </a>
        <details className="mobile-menu">
          <summary aria-label="開啟網站導覽">導覽</summary>
          <nav aria-label="手機版主要導覽">
            <a href="/library">小說書庫</a>\n            <a href="#status">平台狀態</a>
            <a href="#capabilities">目前能力</a>
            <a href="#roadmap">開發原則</a>
          </nav>
        </details>
        <nav className="desktop-nav" aria-label="主要導覽">
          <a href="/library">小說書庫</a>
          <a href="#status">平台狀態</a>
          <a href="#capabilities">目前能力</a>
          <a href="#roadmap">開發原則</a>
        </nav>
      </header>

      <section className="hero" id="top">
        <p className="eyebrow">GRAND NOVEL LIBRARY &amp; ENCYCLOPEDIA PLATFORM</p>
        <h1>讓每一部小說，<br />都擁有自己的知識宇宙。</h1>
        <p>完整保存小說正文，將人物、能力、事件、世界觀與伏筆整理成彼此連動、能回溯原文證據的知識系統。</p>
        <div className="hero-tags"><span>完整正文優先</span><span>原文證據可追溯</span><span>桌面／手機功能一致</span></div>
      </section>

      <div id="status"><SystemHealth /></div>

      <section className="section-block" id="capabilities">
        <div className="section-heading">
          <p className="eyebrow">IMPLEMENTATION STATUS</p>
          <h2>目前實際開發狀態</h2>
          <p>只列出已有程式或仍在建置的能力；介面展示不等於功能完成。</p>
        </div>
        <div className="capability-grid">
          {capabilities.map((item) => (
            <article className="capability-card" key={item.title}>
              <div className="card-topline"><span className="card-status">{item.status}</span></div>
              <h3>{item.title}</h3>
              <p>{item.detail}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="principles" id="roadmap">
        <p className="eyebrow">PRODUCT GUARANTEE</p>
        <h2>不同配置，不同排版；<br />不准減少任何功能。</h2>
        <div className="principle-grid">
          <div><strong>同一套功能</strong><p>電腦、手機和平板使用相同的功能、資料、權限與操作結果。</p></div>
          <div><strong>同一份資料</strong><p>跨裝置讀取同一份後端資料；未完成同步前會明確標示限制。</p></div>
          <div><strong>同一套驗收</strong><p>每個功能都必須通過桌面與手機完整流程測試，才可正式驗收。</p></div>
        </div>
      </section>

      <footer className="site-footer">
        <span>GNLEP · Grand Novel Library &amp; Encyclopedia Platform</span>
        <span>持續建置中 · 不以展示頁冒充完整產品</span>
      </footer>
    </main>
  );
}
