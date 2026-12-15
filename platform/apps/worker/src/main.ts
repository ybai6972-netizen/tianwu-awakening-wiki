import { Worker } from "bullmq";
import IORedis from "ioredis";
const connection = new IORedis(process.env.REDIS_URL ?? "redis://localhost:6379", { maxRetriesPerRequest: null });
const worker = new Worker("gnlep-imports", async (job) => {
  if (job.name === "health-check") return { status: "ok", processedAt: new Date().toISOString() };
  throw new Error(`Unsupported job type: ${job.name}`);
}, { connection, concurrency: Number(process.env.WORKER_CONCURRENCY ?? 2) });
worker.on("completed", (job) => console.info(JSON.stringify({ event: "job.completed", jobId: job.id })));
worker.on("failed", (job, error) => console.error(JSON.stringify({ event: "job.failed", jobId: job?.id, error: error.message })));
async function shutdown() { await worker.close(); await connection.quit(); process.exit(0); }
process.on("SIGTERM", () => void shutdown());
process.on("SIGINT", () => void shutdown());
console.info(JSON.stringify({ event: "worker.started", queue: "gnlep-imports" }));
