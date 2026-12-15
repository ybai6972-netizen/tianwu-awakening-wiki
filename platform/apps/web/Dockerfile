FROM node:20-alpine
WORKDIR /workspace
RUN corepack enable
COPY package.json pnpm-workspace.yaml .npmrc ./
COPY apps/web/package.json apps/web/package.json
COPY packages/contracts/package.json packages/contracts/package.json
RUN pnpm install --no-frozen-lockfile
COPY . .
RUN pnpm --filter @gnlep/contracts build && pnpm --filter @gnlep/web build
ENV NODE_ENV=production
EXPOSE 3000
CMD ["pnpm", "--filter", "@gnlep/web", "start"]
