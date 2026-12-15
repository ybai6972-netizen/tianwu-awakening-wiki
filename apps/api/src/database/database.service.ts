import { Injectable, OnModuleDestroy } from '@nestjs/common';
import { Pool, QueryResultRow } from 'pg';
import Redis from 'ioredis';

@Injectable()
export class DatabaseService implements OnModuleDestroy {
  readonly pool = new Pool({
    connectionString: process.env.DATABASE_URL || 'postgresql://gnlep:local-only-change-me@localhost:5432/gnlep',
    max: Number(process.env.DB_POOL_MAX || 10),
    idleTimeoutMillis: 30000,
    connectionTimeoutMillis: 5000,
  });
  readonly redis = new Redis(process.env.REDIS_URL || 'redis://localhost:6379', {
    lazyConnect: true,
    maxRetriesPerRequest: 1,
    enableOfflineQueue: false,
  });

  async query<T extends QueryResultRow = QueryResultRow>(sql: string, values: unknown[] = []) {
    return this.pool.query<T>(sql, values);
  }

  async readiness() {
    const checks: Record<string, 'ok' | 'error'> = { postgres: 'error', redis: 'error' };
    try {
      await this.pool.query('SELECT 1');
      checks.postgres = 'ok';
    } catch {}
    try {
      if (this.redis.status === 'wait') await this.redis.connect();
      await this.redis.ping();
      checks.redis = 'ok';
    } catch {}
    return { ready: Object.values(checks).every(value => value === 'ok'), checks };
  }

  async onModuleDestroy() {
    await this.pool.end();
    try { await this.redis.quit(); } catch {}
  }
}
