import "reflect-metadata";
import { config } from "dotenv";
config({ path: process.env.ENV_FILE ?? "../../.env" });
import { NestFactory } from "@nestjs/core";
import { SwaggerModule, DocumentBuilder } from "@nestjs/swagger";
import { AppModule } from "./app.module";
async function bootstrap() {
 const app = await NestFactory.create(AppModule);
 app.setGlobalPrefix("api/v1");
 app.enableCors({ origin: process.env.CORS_ORIGIN?.split(",") ?? ["http://localhost:3000"], credentials: true });
 const config = new DocumentBuilder().setTitle("GNLEP API").setDescription("Grand Novel Library & Encyclopedia Platform").setVersion("1.0").build();
 SwaggerModule.setup("api/docs", app, SwaggerModule.createDocument(app, config));
 await app.listen(Number(process.env.PORT ?? 4000), "0.0.0.0");
}
void bootstrap();
