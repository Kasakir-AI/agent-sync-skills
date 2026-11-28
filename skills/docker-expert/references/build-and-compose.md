# Build and Compose examples

## Node application image

This example assumes a standalone npm project with a lockfile, a build script that produces `dist/index.js`, and no build-time dependency on host artifacts. If dependencies need native compilation, install the required tools in the dependency stage and shared libraries in the runtime stage.

```dockerfile
# syntax=docker/dockerfile:1
ARG NODE_IMAGE=node:24-bookworm-slim

FROM ${NODE_IMAGE} AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM ${NODE_IMAGE} AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

Build with `docker build -t my-app:local .`. For releases, set `NODE_IMAGE` to the supported tag and digest tracked by the project. Add public assets or runtime data to the final stage if the entrypoint needs them. Keep code root-owned and grant the runtime user access to designated writable paths only.

For private npm dependencies, supply a credential-bearing npm config from outside the build context. Replace the install line with:

```dockerfile
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc,required=true \
    --mount=type=cache,target=/root/.npm npm ci
```

Build with `docker build --secret "id=npmrc,src=$NPMRC_PATH" -t my-app:local .` after setting `NPMRC_PATH` to the protected file. Secret contents do not invalidate BuildKit's layer cache. If they must be re-read after a rotation, bypass the affected cache or change a separate, non-secret cache key.

## Compose database dependency

This local example assumes the app listens on `0.0.0.0:3000` and implements `DB_PASSWORD_FILE`. Provision an application-specific database role for production. The initialization account below has administrative privileges.

```yaml
services:
  app:
    build:
      context: .
      target: runtime
    ports:
      - "127.0.0.1:3000:3000"
    environment:
      DB_HOST: db
      DB_PORT: "5432"
      DB_NAME: app
      DB_USER: app
      DB_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18-bookworm
    environment:
      POSTGRES_DB: app
      POSTGRES_USER: app
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password
    volumes:
      - db_data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -h 127.0.0.1 -U \"$$POSTGRES_USER\" -d \"$$POSTGRES_DB\""]
      interval: 5s
      timeout: 3s
      retries: 12

secrets:
  db_password:
    file: ${DB_PASSWORD_PATH:?Set DB_PASSWORD_PATH to a protected file}

volumes:
  db_data:
```

Keep the secret file outside the build context and source control. In local Compose, file secrets are bind-mounted. Check readability for the app UID, as Compose cannot remap the UID, GID, or mode of a file-backed secret. Double dollar signs defer variable expansion to the shell inside the container. The TCP check excludes the temporary socket-only server used during initialization. `pg_isready` checks server availability; app readiness can also verify credentials and migrations. Changing the secret file does not reset a password in an already initialized database.

[Build secrets](https://docs.docker.com/build/building/secrets/) · [PostgreSQL image configuration](https://github.com/docker-library/docs/blob/master/postgres/content.md)
