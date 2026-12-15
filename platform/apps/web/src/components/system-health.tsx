"use client";

import { useCallback, useEffect, useState } from "react";

type Health = {
  status: "ok" | "degraded";
  service: string;
  timestamp: string;
  checks: {
    database: "ok" | "unconfigured" | "error";
    redis: "ok" | "unconfigured" | "error";
  };
};

const apiBase = (process.env.NEXT_PUBLIC_GNLEP_API_URL ?? "http://localhost:4000").replace(/\/$/, "");

const labels: Record<Health["checks"]["database"], string> = {
  ok: "正常",
  unconfigured: "未設定",
  error: "異常"
};

export function SystemHealth() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [checkedAt, setCheckedAt] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 8000);
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${apiBase}/api/v1/health`, {
        cache: "no-store",
        signal: controller.signal
      });
      if (!response.ok) throw new Error(`API 回應 ${response.status}`);
      const result = (await response.json()) as Health;
      if (!result || !result.checks || !["ok", "degraded"].includes(result.status)) {
        throw new Error("API 回傳格式不正確");
      }
      setHealth(result);
      setCheckedAt(new Date().toISOString());
    } catch (cause) {
      setHealth(null);
      setError(cause instanceof Error ? cause.message : "無法連線至 API");
      setCheckedAt(new Date().toISOString());
    } finally {
      window.clearTimeout(timeout);
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
    const timer = window.setInterval(() => void refresh(), 30_000);
    return () => window.clearInterval(timer);
  }, [refresh]);

  return (
    <section className="health-panel" aria-labelledby="health-title" aria-live="polite">
      <div className="health-heading">
        <div>
          <p className="eyebrow">LIVE SERVICE CHECK</p>
          <h2 id="health-title">平台服務狀態</h2>
        </div>
        <button className="button button-secondary" type="button" onClick={() => void refresh()} disabled={loading}>
          {loading ? "檢查中…" : "重新檢查"}
        </button>
      </div>
      {health ? (
        <>
          <p className={health.status === "ok" ? "health-status is-ok" : "health-status is-warning"}>
            <span className="health-dot" aria-hidden="true" />
            {health.status === "ok" ? "API、資料庫及 Redis 連線正常" : "服務部分可用，請檢查下方依賴"}
          </p>
          <dl className="health-grid">
            <div><dt>API</dt><dd>{health.service} · 已回應</dd></div>
            <div><dt>PostgreSQL</dt><dd>{labels[health.checks.database]}</dd></div>
            <div><dt>Redis</dt><dd>{labels[health.checks.redis]}</dd></div>
          </dl>
          <p className="health-footnote">伺服器回報時間：{new Date(health.timestamp).toLocaleString("zh-TW")}</p>
        </>
      ) : (
        <div className="health-error" role="status">
          <strong>目前無法取得即時服務狀態</strong>
          <p>{error ?? "尚未完成檢查"}。若是本機開發，請確認 API 已在 {apiBase} 啟動；正式環境請設定 NEXT_PUBLIC_GNLEP_API_URL。</p>
        </div>
      )}
      {checkedAt && <p className="health-footnote">最近檢查：{new Date(checkedAt).toLocaleTimeString("zh-TW")}</p>}
    </section>
  );
}
