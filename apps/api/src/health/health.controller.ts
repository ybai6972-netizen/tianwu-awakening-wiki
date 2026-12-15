import { Controller, Get, ServiceUnavailableException } from '@nestjs/common';
import { DatabaseService } from '../database/database.service';

@Controller('health')
export class HealthController {
  constructor(private readonly db: DatabaseService) {}

  @Get('live')
  live() {
    return { status: 'ok', service: 'gnlep-api', timestamp: new Date().toISOString() };
  }

  @Get('ready')
  async ready() {
    const result = await this.db.readiness();
    if (!result.ready) throw new ServiceUnavailableException(result);
    return { status: 'ready', ...result };
  }
}
