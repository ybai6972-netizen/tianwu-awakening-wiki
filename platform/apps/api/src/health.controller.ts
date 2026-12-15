import { Controller, Get, OnModuleDestroy } from "@nestjs/common";
import { ApiOperation, ApiTags } from "@nestjs/swagger";
import { HealthSchema } from "@gnlep/contracts";
import { PrismaClient } from "@prisma/client";
import Redis from "ioredis";

@ApiTags("system")
@Controller("health")
export class HealthController implements OnModuleDestroy {
  private readonly prisma = process.env.DATABASE_URL ? new PrismaClient() : undefined;
  private readonly redis = process.env.REDIS_URL
    ? new Redis(process.env.REDIS_URL, { lazyConnect: true, maxRetriesPerRequest: 1 })
    : undefined;

  @Get()
  @ApiOperation({ summary: "Read API and dependency health" })
  async getHealth() {
    let database: "ok" | "unconfigured" | "error" = this.prisma ? "error" : "unconfigured";
    let redis: "ok" | "unconfigured" | "error" = this.redis ? "error" : "unconfigured";
    try {
      if (this.prisma) {
        await this.prisma.$queryRawUnsafe("SELECT 1");
        database = "ok";
      }
    } catch {
      database = "error";
    }
    try {
      if (this.redis) {
        if (this.redis.status === "wait") await this.redis.connect();
        await this.redis.ping();
        redis = "ok";
      }
    } catch {
      redis = "error";
    }
    const checks = { database, redis };
    return HealthSchema.parse({
      status: database === "ok" && redis === "ok" ? "ok" : "degraded",
      service: "gnlep-api",
      timestamp: new Date().toISOString(),
      checks
    });
  }

  async onModuleDestroy() {
    await this.prisma?.$disconnect();
    if (this.redis && this.redis.status !== "end") {
      if (this.redis.status === "wait") this.redis.disconnect();
      else await this.redis.quit();
    }
  }
}
