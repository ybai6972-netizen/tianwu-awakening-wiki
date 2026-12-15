import {
  BadRequestException,
  Controller,
  Get,
  NotFoundException,
  Param,
  Query
} from "@nestjs/common";
import { ApiOperation, ApiQuery, ApiTags } from "@nestjs/swagger";
import { PrismaService } from "./prisma.service";

const boundedInt = (value: string | undefined, fallback: number, min: number, max: number) => {
  if (value === undefined || value === "") return fallback;
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed < min || parsed > max) {
    throw new BadRequestException(`參數必須是 ${min} 至 ${max} 的整數`);
  }
  return parsed;
};

@ApiTags("library")
@Controller("works")
export class CatalogController {
  constructor(private readonly prisma: PrismaService) {}

  @Get()
  @ApiOperation({ summary: "List published novels with cursor pagination" })
  @ApiQuery({ name: "q", required: false })
  @ApiQuery({ name: "limit", required: false, description: "1–50; defaults to 20" })
  @ApiQuery({ name: "cursor", required: false, description: "Last work slug from the previous page" })
  async listWorks(
    @Query("q") query?: string,
    @Query("limit") rawLimit?: string,
    @Query("cursor") cursor?: string
  ) {
    const limit = boundedInt(rawLimit, 20, 1, 50);
    const q = query?.trim().slice(0, 120);
    const rows = await this.prisma.work.findMany({
      where: {
        status: "published",
        ...(q ? { OR: [
          { title: { contains: q, mode: "insensitive" as const } },
          { description: { contains: q, mode: "insensitive" as const } }
        ] } : {})
      },
      orderBy: { slug: "asc" },
      ...(cursor ? { cursor: { slug: cursor }, skip: 1 } : {}),
      take: limit + 1,
      select: {
        id: true,
        slug: true,
        title: true,
        description: true,
        updatedAt: true,
        _count: { select: { chapters: true, entities: true } }
      }
    });
    const hasMore = rows.length > limit;
    const items = rows.slice(0, limit).map(({ _count, ...work }) => ({
      ...work,
      chapterCount: _count.chapters,
      encyclopediaEntryCount: _count.entities
    }));
    return { items, nextCursor: hasMore ? items.at(-1)?.slug ?? null : null };
  }

  @Get(":slug")
  @ApiOperation({ summary: "Read a published novel overview" })
  async getWork(@Param("slug") slug: string) {
    const work = await this.prisma.work.findFirst({
      where: { slug, status: "published" },
      select: {
        id: true, slug: true, title: true, description: true, createdAt: true, updatedAt: true,
        _count: { select: { chapters: true, entities: true } }
      }
    });
    if (!work) throw new NotFoundException("找不到已公開的作品");
    return {
      id: work.id, slug: work.slug, title: work.title, description: work.description,
      createdAt: work.createdAt, updatedAt: work.updatedAt,
      chapterCount: work._count.chapters,
      encyclopediaEntryCount: work._count.entities
    };
  }

  @Get(":slug/chapters")
  @ApiOperation({ summary: "List chapter titles for a published novel" })
  @ApiQuery({ name: "after", required: false, description: "Return chapters with ordinal greater than this value" })
  @ApiQuery({ name: "limit", required: false, description: "1–100; defaults to 50" })
  async listChapters(
    @Param("slug") slug: string,
    @Query("after") rawAfter?: string,
    @Query("limit") rawLimit?: string
  ) {
    const after = boundedInt(rawAfter, -1, -1, 1000000);
    const limit = boundedInt(rawLimit, 50, 1, 100);
    const work = await this.prisma.work.findFirst({
      where: { slug, status: "published" },
      select: { id: true }
    });
    if (!work) throw new NotFoundException("找不到已公開的作品");
    const rows = await this.prisma.chapter.findMany({
      where: { workId: work.id, ordinal: { gt: after } },
      orderBy: { ordinal: "asc" },
      take: limit + 1,
      select: {
        id: true, chapterKey: true, ordinal: true, currentVersion: true,
        versions: {
          orderBy: { versionNumber: "desc" },
          take: 1,
          select: { title: true, charCount: true, createdAt: true }
        }
      }
    });
    const hasMore = rows.length > limit;
    const items = rows.slice(0, limit).map(({ versions, ...chapter }) => ({
      ...chapter,
      title: versions[0]?.title ?? "未命名章節",
      charCount: versions[0]?.charCount ?? 0,
      updatedAt: versions[0]?.createdAt ?? null
    }));
    return { items, nextAfter: hasMore ? items.at(-1)?.ordinal ?? null : null };
  }

  @Get(":slug/chapters/:ordinal")
  @ApiOperation({ summary: "Read the current immutable chapter version of a published novel" })
  async getChapter(@Param("slug") slug: string, @Param("ordinal") rawOrdinal: string) {
    const ordinal = boundedInt(rawOrdinal, 0, 0, 1000000);
    const work = await this.prisma.work.findFirst({
      where: { slug, status: "published" },
      select: { id: true, slug: true, title: true, _count: { select: { chapters: true } } }
    });
    if (!work) throw new NotFoundException("找不到已公開的作品");
    const chapter = await this.prisma.chapter.findFirst({
      where: { workId: work.id, ordinal },
      select: { id: true, chapterKey: true, ordinal: true, currentVersion: true }
    });
    if (!chapter) throw new NotFoundException("找不到指定章節");
    const version = await this.prisma.chapterVersion.findUnique({
      where: { chapterId_versionNumber: { chapterId: chapter.id, versionNumber: chapter.currentVersion } },
      select: { title: true, body: true, charCount: true, sourceSha256: true, createdAt: true }
    });
    if (!version) throw new NotFoundException("章節目前版本不存在");
    return {
      work: { id: work.id, slug: work.slug, title: work.title, chapterCount: work._count.chapters },
      chapter: { ...chapter, ...version }
    };
  }
}
