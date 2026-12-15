import { z } from "zod";
export const UuidSchema=z.string().uuid();
export const HealthSchema=z.object({status:z.enum(["ok","degraded"]),service:z.literal("gnlep-api"),timestamp:z.string().datetime(),checks:z.object({database:z.enum(["ok","unconfigured","error"]),redis:z.enum(["ok","unconfigured","error"])})});
export const ImportArtifactSchema=z.object({path:z.string().min(1),media_type:z.string().min(1),bytes:z.number().int().nonnegative(),sha256:z.string().regex(/^[a-f0-9]{64}$/),record_count:z.number().int().nonnegative()});
export const ImportManifestSchema=z.object({protocol_version:z.literal("1.0.0"),bundle_id:UuidSchema,work_id:UuidSchema,source_version_id:UuidSchema,skill_id:z.string().min(1),skill_version:z.string().min(1),schema_version:z.string().min(1),model_provider:z.string().min(1),model_id:z.string().min(1),prompt_version:z.string().min(1),created_at:z.string().datetime(),chapter_coverage:z.object({chapter_ids:z.array(UuidSchema),complete:z.boolean()}),artifacts:z.array(ImportArtifactSchema).min(1)});
export type ImportManifest=z.infer<typeof ImportManifestSchema>;
export type HealthResponse=z.infer<typeof HealthSchema>;

export const TxtImportRequestSchema=z.object({
  slug:z.string().min(1).max(120).regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/),
  title:z.string().min(1).max(300),
  sourceName:z.string().min(1).max(500),
  text:z.string().min(1).max(20_000_000)
});
export const TxtImportResponseSchema=z.object({
  importJobId:UuidSchema,
  workId:UuidSchema,
  sourceVersionId:UuidSchema,
  status:z.literal("succeeded"),
  chapterCount:z.number().int().positive(),
  totalCharacters:z.number().int().positive(),
  sourceSha256:z.string().regex(/^[a-f0-9]{64}$/),
  duplicate:z.boolean()
});
export type TxtImportRequest=z.infer<typeof TxtImportRequestSchema>;
export type TxtImportResponse=z.infer<typeof TxtImportResponseSchema>;
