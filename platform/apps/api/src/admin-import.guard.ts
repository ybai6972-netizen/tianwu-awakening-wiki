import {
  CanActivate,
  ExecutionContext,
  Injectable,
  UnauthorizedException
} from "@nestjs/common";
import { timingSafeEqual } from "node:crypto";

@Injectable()
export class AdminImportGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const expected = process.env.GNLEP_ADMIN_TOKEN;
    const request = context.switchToHttp().getRequest<{ header: (name: string) => string | undefined }>();
    const supplied = request.header("x-gnlep-admin-token");
    if (!expected || !supplied) throw new UnauthorizedException("管理匯入端點未授權");
    const expectedBuffer = Buffer.from(expected, "utf8");
    const suppliedBuffer = Buffer.from(supplied, "utf8");
    if (expectedBuffer.length !== suppliedBuffer.length || !timingSafeEqual(expectedBuffer, suppliedBuffer)) {
      throw new UnauthorizedException("管理匯入端點未授權");
    }
    return true;
  }
}
