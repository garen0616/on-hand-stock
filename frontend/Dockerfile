FROM node:20-bullseye-slim AS build
WORKDIR /app

COPY frontend/package*.json ./
RUN npm ci

COPY frontend .
RUN npm run build

FROM node:20-bullseye-slim AS runtime
WORKDIR /app

RUN npm install -g serve
COPY --from=build /app/dist ./dist

ENV PORT=4173
EXPOSE 4173

CMD ["sh", "-c", "serve -s dist -l tcp://0.0.0.0:${PORT:-4173}"]
