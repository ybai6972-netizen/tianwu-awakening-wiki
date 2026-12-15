export const dynamic = 'force-dynamic';

type ApiState = { connected: boolean; count?: number; message: string };

async function getApiState(): Promise<ApiState> {
  const base = process.env.GNLEP_API_URL || 'http://localhost:3001/api/v1';
  try {
    const response = await fetch(`${base}/works?limit=1`, { cache: 'no-store', signal: AbortSignal.timeout(2500) });
    if (!response.ok) return { connected: false, message: `API 回應狀態 ${response.status}` };
    const data = await response.json();
    return { connected: true, count: data.items?.length ?? 0, message: 'API 已連線；作品列表來自 PostgreSQL。' };
  } catch {
    return { connected: false, message: 'API 尚未連線。此開發骨架不會用假資料冒充正式作品。' };
  }
}

export default async function HomePage() {
  const api = await getApiState();
  return <main>
    <p className="muted">GNLEP · Grand Novel Library &amp; Encyclopedia Platform</p>
    <h1>小說解析百科</h1>
    <p>小說閱讀、百科知識、原文證據與 AI 解析的整合平台。</p>
    <section className="panel">
      <h2>平台服務狀態</h2>
      <p><strong>{api.connected ? 'API 已連線' : 'API 尚未連線'}</strong></p>
      <p>{api.message}</p>
      {api.connected && <p>目前 API 回傳作品數（此查詢頁面取樣）：{api.count}</p>}
    </section>
    <p className="muted">目前正式閱讀站仍在 GitHub Pages。新版平台尚在分階段建置，這個入口不會將未實作的功能標示為已完成。</p>
  </main>;
}
