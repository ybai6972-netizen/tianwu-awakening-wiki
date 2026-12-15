import {
  BadRequestException,
  ConflictException,
  Injectable
} from "@nestjs/common";
import { createHash } from "node:crypto";
import { mkdir, unlink, writeFile } from "node:fs/promises";
import { basename, dirname, join, resolve } from "node:path";
import {
  TxtImportRequestSchema,
  TxtImportResponseSchema,
  type TxtImportRequest,
  type TxtImportResponse
} from "@gnlep/contracts";
import { PrismaService } from "./prisma.service";

type ChapterDraft = { key: string; title: string; body: string; ordinal: number };
const sha256 = (value: string) => createHash("sha256").update(value, "utf8").digest("hex");

function splitChapters(text: string, sourceName: string): ChapterDraft[] {
  const heading = /^\s*(第(?:[0-9]{1,6}|[零〇一二三四五六七八九十百千萬两兩]+)章(?:[ \t：:、.．\-—【\[\(（「『《].*)?|Chapter\s+\d+(?:[ \t:：.\-—].*)?)\s*$/gim;
  const matches = [...text.matchAll(heading)];
  if (matches.length === 0) {
    const body = text.trim();
    if (!body) throw new BadRequestException("TXT 內容沒有可匯入的正文");
    return [{ key: "chapter-0001", title: basename(sourceName).replace(/\.[^.]+$/, "") || "正文", body, ordinal: 1 }];
  }

  const chapters: ChapterDraft[] = [];
  const preamble = text.slice(0, matches[0]?.index ?? 0).trim();
  if (preamble) chapters.push({ key: "chapter-0000", title: "序章／未標題前文", body: preamble, ordinal: 0 });

  matches.forEach((match, index) => {
    const start = (match.index ?? 0) + match[0].length;
    const nextMatch = matches[index + 1];
    const end = nextMatch ? (nextMatch.index ?? text.length) : text.length;
    const body = text.slice(start, end).trim();
    const title = (match[1] ?? match[0]).trim();
    if (body) chapters.push({ key: `chapter-${String(chapters.length + 1).padStart(4, "0")}`, title, body, ordinal: chapters.length + 1 });
  });

  if (!chapters.length) throw new BadRequestException("找到了章節標題，但沒有任何章節正文");
  return chapters;
}

@Injectable()
export class TxtImportService {
  constructor(private readonly prisma: PrismaService) {}

  async importTxt(input: unknown, idempotencyKey: string | undefined): Promise<TxtImportResponse> {
    const parsed = TxtImportRequestSchema.safeParse(input);
    if (!parsed.success) {
      throw new BadRequestException({ message: "TXT 匯入資料格式錯誤", issues: parsed.error.flatten() });
    }
    if (!idempotencyKey || idempotencyKey.length < 8 || idempotencyKey.length > 128) {
      throw new BadRequestException("請提供 8 至 128 字元的 Idempotency-Key 標頭");
    }
    const data: TxtImportRequest = parsed.data;
    const normalizedText = data.text.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
    const sourceHash = sha256(normalizedText);
    const root = resolve(process.env.STORAGE_ROOT ?? ".data");
    const storageKey = join("source-files", data.slug, `${sourceHash}.txt`).replace(/\\/g, "/");
    const absolutePath = join(root, "source-files", data.slug, `${sourceHash}.txt`);
    const chapters = splitChapters(normalizedText, data.sourceName);

    const existingWork = await this.prisma.work.findUnique({ where: { slug: data.slug } });
    if (existingWork) {
      const existingJob = await this.prisma.importJob.findUnique({
        where: { workId_idempotencyKey: { workId: existingWork.id, idempotencyKey } },
        include: { sourceVersion: true }
      });
      if (existingJob?.sourceVersion) {
        const chapterCount = await this.prisma.chapterVersion.count({ where: { sourceVersionId: existingJob.sourceVersion.id } });
        const versions = await this.prisma.chapterVersion.aggregate({ where: { sourceVersionId: existingJob.sourceVersion.id }, _sum: { charCount: true } });
        return TxtImportResponseSchema.parse({
          importJobId: existingJob.id,
          workId: existingWork.id,
          sourceVersionId: existingJob.sourceVersion.id,
          status: "succeeded",
          chapterCount,
          totalCharacters: versions._sum.charCount ?? normalizedText.length,
          sourceSha256: existingJob.sourceVersion.sourceSha256,
          duplicate: true
        });
      }
    }

    await mkdir(dirname(absolutePath), { recursive: true });
    let createdFile = false;
    await writeFile(absolutePath, normalizedText, { encoding: "utf8", flag: "wx" }).then(() => {
      createdFile = true;
    }).catch((error: NodeJS.ErrnoException) => {
      if (error.code !== "EEXIST") throw error;
    });

    try {
      const result = await this.prisma.$transaction(async (tx) => {
        const work = existingWork ?? await tx.work.create({
          data: { slug: data.slug, title: data.title, status: "draft" }
        });
        const priorVersionCount = await tx.workSourceVersion.count({ where: { workId: work.id } });
        const sourceVersion = await tx.workSourceVersion.create({
          data: {
            workId: work.id,
            versionNumber: priorVersionCount + 1,
            sourceName: data.sourceName,
            sourceSha256: sourceHash,
            status: "imported"
          }
        });
        await tx.sourceFile.create({
          data: {
            sourceVersionId: sourceVersion.id,
            path: data.sourceName,
            mediaType: "text/plain; charset=utf-8",
            byteSize: Buffer.byteLength(normalizedText, "utf8"),
            sha256: sourceHash,
            storageKey
          }
        });

        for (const chapter of chapters) {
          const existingChapter = await tx.chapter.findUnique({
            where: { workId_chapterKey: { workId: work.id, chapterKey: chapter.key } }
          });
          const chapterRecord = existingChapter
            ? await tx.chapter.update({
                where: { id: existingChapter.id },
                data: {
                  sourceVersionId: sourceVersion.id,
                  ordinal: chapter.ordinal,
                  currentVersion: existingChapter.currentVersion + 1
                }
              })
            : await tx.chapter.create({
                data: {
                  workId: work.id,
                  sourceVersionId: sourceVersion.id,
                  chapterKey: chapter.key,
                  ordinal: chapter.ordinal,
                  currentVersion: 1
                }
              });
          await tx.chapterVersion.create({
            data: {
              chapterId: chapterRecord.id,
              sourceVersionId: sourceVersion.id,
              versionNumber: chapterRecord.currentVersion,
              title: chapter.title,
              sourceSha256: sha256(chapter.body),
              body: chapter.body,
              charCount: chapter.body.length
            }
          });
        }

        const job = await tx.importJob.create({
          data: {
            workId: work.id,
            sourceVersionId: sourceVersion.id,
            idempotencyKey,
            status: "succeeded",
            stage: "persisted"
          }
        });
        return { work, sourceVersion, job };
      });

      return TxtImportResponseSchema.parse({
        importJobId: result.job.id,
        workId: result.work.id,
        sourceVersionId: result.sourceVersion.id,
        status: "succeeded",
        chapterCount: chapters.length,
        totalCharacters: chapters.reduce((sum, chapter) => sum + chapter.body.length, 0),
        sourceSha256: sourceHash,
        duplicate: false
      });
    } catch (error) {
      if (createdFile) await unlink(absolutePath).catch(() => undefined);
      if (String(error).includes("Unique constraint")) {
        throw new ConflictException("作品章節或來源版本已存在；請確認匯入版本與 Idempotency-Key");
      }
      throw error;
    }
  }
}
