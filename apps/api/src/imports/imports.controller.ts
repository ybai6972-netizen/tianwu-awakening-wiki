import {
  BadRequestException, Body, Controller, Headers, Post, ServiceUnavailableException, UnauthorizedException,
  UploadedFile, UseInterceptors,
} from '@nestjs/common';
import { FileInterceptor } from '@nestjs/platform-express';
import { timingSafeEqual } from 'node:crypto';
import { ImportsService } from './imports.service';

@Controller('admin/imports')
export class ImportsController {
  constructor(private readonly imports: ImportsService) {}

  @Post()
  @UseInterceptors(FileInterceptor('file', { limits: { fileSize: 100 * 1024 * 1024 } }))
  async importText(
    @UploadedFile() file: Express.Multer.File | undefined,
    @Body('slug') slug: string | undefined,
    @Body('title') title: string | undefined,
    @Headers('x-gnlep-admin-token') token: string | undefined,
    @Headers('idempotency-key') idempotencyKey: string | undefined,
  ) {
    const expected = process.env.GNLEP_ADMIN_TOKEN;
    if (!expected) throw new ServiceUnavailableException('Admin import is disabled until GNLEP_ADMIN_TOKEN is configured.');
    if (!token) throw new UnauthorizedException('Invalid admin token.');
    const expectedBytes = Buffer.from(expected, 'utf8');
    const suppliedBytes = Buffer.from(token, 'utf8');
    if (expectedBytes.length !== suppliedBytes.length || !timingSafeEqual(expectedBytes, suppliedBytes)) {
      throw new UnauthorizedException('Invalid admin token.');
    }
    if (!file) throw new BadRequestException('A TXT file field named file is required.');
    return this.imports.importTxt(file, idempotencyKey, slug, title);
  }
}
