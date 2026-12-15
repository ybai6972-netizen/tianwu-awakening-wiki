import { Module } from "@nestjs/common";
import { HealthController } from "./health.controller";
import { PrismaService } from "./prisma.service";
import { TxtImportController } from "./txt-import.controller";
import { TxtImportService } from "./txt-import.service";
import { AdminImportGuard } from "./admin-import.guard";

@Module({
  controllers: [HealthController, TxtImportController],
  providers: [PrismaService, TxtImportService, AdminImportGuard]
})
export class AppModule {}
