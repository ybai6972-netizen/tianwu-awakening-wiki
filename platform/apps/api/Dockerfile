FROM node:20-alpine
WORKDIR /workspace
RUN corepack enable
COPY package.json pnpm-workspace.yaml .npmrc ./
COPY apps/api/package.json apps/api/package.json
COPY packages/contracts/package.json packages/contracts/package.json
RUN pnpm install --no-frozen-lockfile
COPY . .
RUN pnpm --filter @gnlep/contracts build && pnpm --filter @gnlep/api build
ENV NODE_ENV=production
EXPOSE 4000
CMD ["pnpm", "--filter", "@gnlep/api", "start:prod"]
