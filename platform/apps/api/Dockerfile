FROM node:20-alpine
WORKDIR /workspace
RUN corepack enable
COPY package.json pnpm-workspace.yaml .npmrc ./
COPY apps/api/package.json apps/api/package.json
COPY packages/contracts/package.json packages/contracts/package.json
COPY packages/database/package.json packages/database/package.json
RUN pnpm install --no-frozen-lockfile
COPY . .
ENV DATABASE_URL=postgresql://gnlep:build_only@127.0.0.1:5432/gnlep?schema=public
RUN pnpm --filter @gnlep/contracts build && pnpm --filter @gnlep/database db:generate && pnpm --filter @gnlep/api build
ENV NODE_ENV=production
EXPOSE 4000
CMD ["sh", "-c", "pnpm --filter @gnlep/database db:deploy && pnpm --filter @gnlep/api start:prod"]
