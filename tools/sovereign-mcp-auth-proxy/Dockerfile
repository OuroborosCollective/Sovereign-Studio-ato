FROM node:22-alpine@sha256:4e5e4d771c83a7427bf92fa7706b43a3bb0e0374ff2583319a4af2e46e05e694
LABEL org.ouroboros.mcp.proxy-context="sovereign.mcp.proxy-context.v1"

WORKDIR /app
ENV NODE_ENV=production

COPY package.json pnpm-lock.yaml ./
RUN corepack enable && corepack prepare pnpm@9.12.2 --activate \
    && pnpm install --prod --frozen-lockfile --ignore-scripts

COPY src ./src

USER node
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=3s --start-period=15s --retries=3 CMD ["node", "src/healthcheck.mjs"]
CMD ["node", "src/server.mjs"]
