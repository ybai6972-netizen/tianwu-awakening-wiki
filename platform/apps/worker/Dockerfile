FROM node:20-alpine
WORKDIR /workspace
RUN corepack enable
COPY package.json pnpm-workspace.yaml .npmrc ./
COPY apps/worker/package.json apps/worker/package.json
RUN pnpm install --no-frozen-lockfile
COPY . .
RUN pnpm --filter @gnlep/worker build
ENV NODE_ENV=production
CMD ["pnpm", "--filter", "@gnlep/worker", "start"]
