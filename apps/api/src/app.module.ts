import { Module } from '@nestjs/common';
import { DatabaseModule } from './database/database.module';
import { HealthModule } from './health/health.module';
import { WorksModule } from './works/works.module';
import { ImportsModule } from './imports/imports.module';
import { EntitiesModule } from './entities/entities.module';

@Module({
  imports: [DatabaseModule, HealthModule, WorksModule, ImportsModule, EntitiesModule],
})
export class AppModule {}
