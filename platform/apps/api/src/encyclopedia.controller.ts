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

function pageSize(value: string | undefined): number {
  if (!value) return 30;
  const n = Number(value);
  if (!Number.isInteger(n) || n < 1 || n > 100) {
    throw new BadRequestException("limit 必須是 1 至 100 的整數");
  }
  return n;
}

@ApiTags("encyclopedia")
@Controller("works/:slug/encyclopedia")
export class EncyclopediaController {
  constructor(private readonly prisma: PrismaService) {}

  private async publishedWorkId(slug: string): Promise<string> {
    const work = await this.prisma.work.findFirst({
      where: { slug, status: "published" },
      select: { id: true }
    });
    if (!work) throw new NotFoundException("找不到已公開的作品");
    return work.id;
  }

  @Get()
  @ApiOperation({ summary: "Search evidence-backed encyclopedia entities in a published novel" })
  @ApiQuery({ name: "q", required: false })
  @ApiQuery({ name: "type", required: false })
  @ApiQuery({ name: "after", required: false, description: "Last normalized entity slug from the previous page" })
  @ApiQuery({ name: "limit", required: false, description: "1–100; defaults to 30" })
  async listEntities(
    @Param("slug") slug: string,
    @Query("q") query?: string,
    @Query("type") type?: string,
    @Query("after") after?: string,
    @Query("limit") rawLimit?: string
  ) {
    const workId = await this.publishedWorkId(slug);
    const limit = pageSize(rawLimit);
    const q = query?.trim().slice(0, 120);
    const entityType = type?.trim().slice(0, 60);
    const rows = await this.prisma.entity.findMany({
      where: {
        workId,
        ...(entityType ? { entityType } : {}),
        ...(q ? {
          OR: [
            { canonicalName: { contains: q, mode: "insensitive" } },
            { aliases: { some: { alias: { contains: q, mode: "insensitive" } } } }
          ]
        } : {}),
        ...(after ? { normalizedSlug: { gt: after } } : {})
      },
      orderBy: { normalizedSlug: "asc" },
      take: limit + 1,
      select: {
        id: true,
        entityType: true,
        normalizedSlug: true,
        canonicalName: true,
        aliases: { select: { alias: true }, orderBy: { normalized: "asc" } },
        _count: { select: { facts: true, relationshipsOut: true, relationshipsIn: true } }
      }
    });
    const hasMore = rows.length > limit;
    const items = rows.slice(0, limit).map(({ _count, aliases, ...entity }) => ({
      ...entity,
      aliases: aliases.map((item) => item.alias),
      factCount: _count.facts,
      relationshipCount: _count.relationshipsOut + _count.relationshipsIn
    }));
    return { items, nextCursor: hasMore ? items.at(-1)?.normalizedSlug ?? null : null };
  }

  @Get(":entitySlug")
  @ApiOperation({ summary: "Read an encyclopedia entity with facts, source evidence and relationships" })
  async getEntity(
    @Param("slug") slug: string,
    @Param("entitySlug") entitySlug: string
  ) {
    const workId = await this.publishedWorkId(slug);
    const entity = await this.prisma.entity.findFirst({
      where: { workId, normalizedSlug: entitySlug },
      select: {
        id: true,
        entityType: true,
        normalizedSlug: true,
        canonicalName: true,
        createdAt: true,
        aliases: { select: { alias: true }, orderBy: { normalized: "asc" } },
        facts: {
          orderBy: [{ validFrom: "asc" }, { createdAt: "asc" }],
          select: {
            id: true,
            factType: true,
            value: true,
            validFrom: true,
            validTo: true,
            confidence: true,
            evidence: {
              select: {
                quoteText: true,
                startOffset: true,
                endOffset: true,
                chapterVersion: {
                  select: {
                    title: true,
                    chapter: { select: { chapterKey: true, ordinal: true } }
                  }
                }
              }
            }
          }
        },
        relationshipsOut: {
          select: {
            relationType: true,
            properties: true,
            toEntity: { select: { normalizedSlug: true, canonicalName: true, entityType: true } },
            evidence: {
              select: {
                quoteText: true,
                chapterVersion: { select: { title: true, chapter: { select: { ordinal: true } } } }
              }
            }
          }
        },
        relationshipsIn: {
          select: {
            relationType: true,
            properties: true,
            fromEntity: { select: { normalizedSlug: true, canonicalName: true, entityType: true } },
            evidence: {
              select: {
                quoteText: true,
                chapterVersion: { select: { title: true, chapter: { select: { ordinal: true } } } }
              }
            }
          }
        }
      }
    });
    if (!entity) throw new NotFoundException("找不到指定百科條目");
    return {
      ...entity,
      aliases: entity.aliases.map((item) => item.alias),
      relationships: [
        ...entity.relationshipsOut.map((item) => ({
          direction: "outgoing",
          relationType: item.relationType,
          properties: item.properties,
          relatedEntity: item.toEntity,
          evidence: item.evidence
        })),
        ...entity.relationshipsIn.map((item) => ({
          direction: "incoming",
          relationType: item.relationType,
          properties: item.properties,
          relatedEntity: item.fromEntity,
          evidence: item.evidence
        }))
      ],
      relationshipsOut: undefined,
      relationshipsIn: undefined
    };
  }
}
