import { Controller, Get } from "@nestjs/common";
import { ApiOperation, ApiTags } from "@nestjs/swagger";
import { HealthSchema } from "@gnlep/contracts";
@ApiTags("system")
@Controller("health")
export class HealthController {
 @Get()
 @ApiOperation({ summary: "Read API process health" })
 getHealth() {
  return HealthSchema.parse({
   status: "ok", service: "gnlep-api", timestamp: new Date().toISOString(),
   checks: { database: "unconfigured", redis: "unconfigured" }
  });
 }
}
