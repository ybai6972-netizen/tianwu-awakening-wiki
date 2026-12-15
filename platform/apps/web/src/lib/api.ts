const API_BASE = (
  process.env.GNLEP_API_URL ??
  process.env.NEXT_PUBLIC_GNLEP_API_URL ??
  "http://localhost:4000"
).replace(/\/$/, "");

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}/api/v1${path}`, { cache: "no-store" });
  if (!response.ok) {
    if (response.status === 404) throw new Error("NOT_FOUND");
    throw new Error(`API_ERROR_${response.status}`);
  }
  return response.json() as Promise<T>;
}
