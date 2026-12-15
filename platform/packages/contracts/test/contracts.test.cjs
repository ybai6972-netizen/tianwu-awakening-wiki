const test = require("node:test");
const assert = require("node:assert/strict");
const { ImportManifestSchema, HealthSchema, TxtImportRequestSchema, TxtImportResponseSchema } = require("../dist/index.js");
const valid = {
 protocol_version:"1.0.0", bundle_id:"11111111-1111-4111-8111-111111111111",
 work_id:"22222222-2222-4222-8222-222222222222", source_version_id:"33333333-3333-4333-8333-333333333333",
 skill_id:"novel-prose-engine", skill_version:"2.20.0", schema_version:"1.0.0",
 model_provider:"openai", model_id:"gpt", prompt_version:"1", created_at:"2026-12-15T00:00:00.000Z",
 chapter_coverage:{chapter_ids:["44444444-4444-4444-8444-444444444444"],complete:true},
 artifacts:[{path:"chapter_summaries.json",media_type:"application/json",bytes:10,sha256:"a".repeat(64),record_count:1}]
};
test("validates a complete Skill import manifest",()=>assert.equal(ImportManifestSchema.parse(valid).protocol_version,"1.0.0"));
test("rejects malformed artifact hashes",()=>assert.equal(ImportManifestSchema.safeParse({...valid,artifacts:[{...valid.artifacts[0],sha256:"bad"}]}).success,false));
test("validates the health response envelope",()=>assert.equal(HealthSchema.parse({status:"ok",service:"gnlep-api",timestamp:new Date().toISOString(),checks:{database:"unconfigured",redis:"unconfigured"}}).service,"gnlep-api"));

test("accepts a bounded TXT import request",()=>assert.equal(TxtImportRequestSchema.safeParse({slug:"sample-novel",title:"Sample Novel",sourceName:"sample.txt",text:"第1章\n正文"}).success,true));
test("rejects unsafe slugs and oversized TXT payloads",()=>{
 assert.equal(TxtImportRequestSchema.safeParse({slug:"../escape",title:"x",sourceName:"x.txt",text:"body"}).success,false);
 assert.equal(TxtImportRequestSchema.safeParse({slug:"sample",title:"x",sourceName:"x.txt",text:"x".repeat(20_000_001)}).success,false);
});
test("validates TXT import response",()=>assert.equal(TxtImportResponseSchema.parse({importJobId:"11111111-1111-4111-8111-111111111111",workId:"22222222-2222-4222-8222-222222222222",sourceVersionId:"33333333-3333-4333-8333-333333333333",status:"succeeded",chapterCount:2,totalCharacters:12,sourceSha256:"a".repeat(64),duplicate:false}).chapterCount,2));
