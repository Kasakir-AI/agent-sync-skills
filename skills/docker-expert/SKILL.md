---
name: docker-expert
description: "Build, optimize, and troubleshoot Docker images and Compose services. Use when editing Dockerfiles, improving build caching, handling container secrets, or debugging service startup and networking."
---

# Docker images and Compose

## Build and run

- Read the build context, Dockerfile targets, lockfile, deployment architecture, and entrypoint first. For compiled artifacts and native dependencies, keep the build and runtime architecture and libc compatible.
- Select a supported base with the runtime libraries you need. Pin release bases by tag and digest; refresh the digests through tracked updates. Use a builder stage when it keeps build tools and development dependencies out of the runtime image.
- Copy lockfiles and dependency manifests before frequently changing source. Install from the lockfile and use BuildKit cache mounts for package downloads. Copy only runtime inputs into the final stage.
- Tailor [the .dockerignore template](assets/.dockerignore) to the actual build context. A Dockerfile-specific ignore file takes precedence over the root one. Verify that every `COPY` source is available and that secrets and host-built dependencies stay outside the context.
- For Debian-family images, put `apt-get update`, `apt-get install --no-install-recommends`, and removal of `/var/lib/apt/lists/*` in the same layer.
- Run the application as an unprivileged user. Limit write access to required directories and ensure mounted volumes permit writes by that UID. Use exec-form `CMD` or `ENTRYPOINT` for signal delivery. Use an init process if the app spawns children it cannot reap.
- Pass build secrets via BuildKit `--secret` and `RUN --mount=type=secret`. Build arguments, image environment variables, and ordinary copied files can expose credentials in build outputs. The consuming step must also avoid persisting or printing secrets.

## Compose services

- Use `docker compose` and omit the obsolete top-level `version` key. Resolve dependencies by service name and container port. Publish only ports that clients outside the Compose network need.
- Use `depends_on` with `condition: service_healthy` when a dependency must be ready on initial startup. Health checks run inside the container and need a command present there. The app still needs reconnect behavior after a dependency restarts.
- Grant runtime secrets per service and read the mounted files. An image's `*_FILE` variables work only when its entrypoint implements them. With local Compose, protect the source files on the host as well.
- Match named volume destinations to the selected image version. Treat database major upgrades as migrations and keep persisted data when recreating services.

## Diagnose

```sh
docker build --check .
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
docker compose logs --tail 100 app
docker image history my-app:local
```

Use `--check` and `--wait` with a BuildKit and Compose installation that supports them. Run the unprivileged image and exercise its health endpoint and shutdown on the deployment platform. Use `--pull --no-cache` when investigating cache effects or refreshing tagged bases. A digest pin stays fixed until changed.

See [build and Compose examples](references/build-and-compose.md) for a Node build, a secret mount, and a database health check. [Docker build checks](https://docs.docker.com/build/checks/) · [Compose secrets](https://docs.docker.com/compose/how-tos/use-secrets/)
