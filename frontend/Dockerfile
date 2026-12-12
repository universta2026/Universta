# Next.js website image (production). Build context: frontend/
# Needs `output: "standalone"` in next.config.ts (small image, no node_modules at runtime).
FROM node:22-alpine AS base
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app

# ---- dependencies (cached while package-lock.json is unchanged) ----
FROM base AS deps
COPY package.json package-lock.json ./
RUN npm ci

# ---- build ----
FROM base AS build
COPY --from=deps /app/node_modules ./node_modules
COPY . .
# NEXT_PUBLIC_* values are written into the browser code at build time, so they are build arguments.
# API_URL is also read by middleware.ts, whose environment is fixed at build time as well: it is always the address inside the Docker network.
ARG NEXT_PUBLIC_DIRECTUS_URL=http://localhost:8055
ARG API_URL=http://api:8000/api
ENV NEXT_PUBLIC_DIRECTUS_URL=$NEXT_PUBLIC_DIRECTUS_URL \
    API_URL=$API_URL
RUN npm run build

# ---- run ----
FROM base AS run
ENV NODE_ENV=production \
    PORT=3000 \
    HOSTNAME=0.0.0.0
COPY --from=build /app/public ./public
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
USER node
EXPOSE 3000
# the revalidate route answers 403 to a request without the secret: cheap proof that the server is up
HEALTHCHECK --interval=15s --timeout=4s --start-period=25s --retries=5 \
    CMD node -e "fetch('http://127.0.0.1:3000/api/revalidate',{method:'POST'}).then(r=>process.exit(r.status===403?0:1)).catch(()=>process.exit(1))"
CMD ["node", "server.js"]
