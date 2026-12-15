import { Module } from "@nestjs/common";
import { HealthController } from "./health.controller";
import { PrismaService } from "./prisma.service";
import { TxtImportController } from "./txt-import.controller";
import { TxtImportService } from "./txt-import.service";
import { AdminImportGuard } from "./admin-import.guard";
import { CatalogController } from "./catalog.controller";
import { EncyclopediaController } from "./encyclopedia.controller";

@Module({
  controllers: [HealthController, TxtImportController, CatalogController, EncyclopediaController],
  providers: [PrismaService, TxtImportService, AdminImportGuard]
})
export class AppModule {}
