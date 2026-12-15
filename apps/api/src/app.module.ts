import { Module } from '@nestjs/common';
import { DatabaseModule } from './database/database.module';
import { HealthModule } from './health/health.module';
import { WorksModule } from './works/works.module';

@Module({
  imports: [DatabaseModule, HealthModule, WorksModule],
})
export class AppModule {}
