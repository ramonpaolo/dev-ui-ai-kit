# Container Package Development

Single Docker image with:

- `nginx` exposed only on port `80`
- `opencode` accessible at `/opencode/`
- `nanobot` accessible at the root `/`
- `git` installed with private clone support via `GIT_TOKEN`
- `opencode` built from fork `ramonpaolo/opencode` on branch `feat/subpath-support`
- `nanobot` cloned from official repository `HKUDS/nanobot` on branch `main`
- `nanobot webui` started in dev mode with `npm run dev`

## Build

```bash
docker build -t ai-dev-gateway .
```

## Run

```bash
docker run --rm -it \
  -p 80:80 \
  -e GIT_TOKEN=ghp_xxx \
  ai-dev-gateway
```

## Docker Compose

```bash
docker compose up --build
```

By default, compose publishes at `http://localhost:8080`.

If you want to change the local port:

```bash
HOST_PORT=3000 docker compose up --build
```

Example with all variables to run locally:

```bash
HOST_PORT=80 MINIMAX_API_KEY="sk-cp-" OPENCODE_CONFIG_CONTENT='{"model":"minimax/minimax-m2.7-highspeed"}' NANOBOT_API_KEY="sk-cp-" NANOBOT_PROVIDER="minimax" NANOBOT_MODEL="minimax-m2.7-highspeed" docker compose up --build
```

## URLs

- `http://localhost/opencode/` # Access to OpenCode Web
- `http://localhost/` # Access to Nanobot WebUI

## Notes

- The container and internal data are ephemeral by default.
- `nginx` is the only public-facing process.
- `opencode` and `nanobot` run in the background; if one crashes, the corresponding route should fail, but the container stays alive.
- `GIT_TOKEN` support was designed for GitHub HTTPS PAT.
- `opencode` starts with `--base-path /opencode`.
- `nanobot` starts with `nanobot gateway` and the WebUI runs in dev mode via `npm run dev` from the `main` branch checkout.
