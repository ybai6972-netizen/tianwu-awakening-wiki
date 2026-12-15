import { Body, Controller, Headers, Post, UseGuards } from "@nestjs/common";
import { ApiHeader, ApiOperation, ApiTags } from "@nestjs/swagger";
import { TxtImportService } from "./txt-import.service";
import { AdminImportGuard } from "./admin-import.guard";

@ApiTags("imports")
@Controller("imports")
@UseGuards(AdminImportGuard)
export class TxtImportController {
  constructor(private readonly imports: TxtImportService) {}

  @Post("txt")
  @ApiOperation({ summary: "Import a UTF-8 TXT novel and persist chapter versions" })
  @ApiHeader({ name: "Idempotency-Key", required: true, description: "Stable key for safe request retries" })
  async importTxt(
    @Body() body: unknown,
    @Headers("idempotency-key") idempotencyKey?: string
  ) {
    return this.imports.importTxt(body, idempotencyKey);
  }
}
