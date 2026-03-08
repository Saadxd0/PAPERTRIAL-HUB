# ---- Dependencies stage ----
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --prefer-offline

# ---- Builder stage ----
FROM node:20-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
ENV NEXT_PUBLIC_API_URL=/api/v1
RUN npm run build

# ---- Runtime stage ----
FROM node:20-alpine AS runtime
LABEL maintainer="docuflow@company.internal"
LABEL org.opencontainers.image.title="DocuFlow Frontend"
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
ENV HOSTNAME=0.0.0.0
RUN addgroup -S docuflow && adduser -S docuflow -G docuflow
COPY --from=builder --chown=docuflow:docuflow /app/public ./public
COPY --from=builder --chown=docuflow:docuflow /app/.next/standalone ./
COPY --from=builder --chown=docuflow:docuflow /app/.next/static ./.next/static
USER docuflow
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD wget -qO- http://localhost:3000 2>/dev/null || exit 1
CMD ["node", "server.js"]
