FROM python:3.12-slim-bookworm

ARG OPENCODE_GIT_OWNER="ramonpaolo"
ARG OPENCODE_GIT_REF="feat/subpath-support"
ARG NANOBOT_GIT_OWNER="HKUDS"
ARG NANOBOT_GIT_REF="main"

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV OPENCODE_PORT=4096
ENV NANOBOT_PORT=18790
ENV NANOBOT_WEBUI_PORT=5173
ENV NANOBOT_SRC_DIR=/opt/nanobot-src
ENV GIT_ASKPASS=/usr/local/bin/git-askpass.sh
ENV GIT_TERMINAL_PROMPT=0
ENV BUN_INSTALL=/root/.bun
ENV PATH=/root/.bun/bin:${PATH}

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    gnupg \
    nginx \
    unzip \
    build-essential \
  && mkdir -p /etc/apt/keyrings \
  && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
    | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
  && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_20.x nodistro main" \
    > /etc/apt/sources.list.d/nodesource.list \
  && apt-get update \
  && apt-get install -y --no-install-recommends nodejs \
  && curl -fsSL https://bun.sh/install | bash \
  && rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 --branch "${OPENCODE_GIT_REF}" "https://github.com/${OPENCODE_GIT_OWNER}/opencode.git" /tmp/opencode-src \
  && cd /tmp/opencode-src \
  && bun install --frozen-lockfile \
  && bun run --cwd packages/opencode build --single --skip-install \
  && install -m 0755 "$(find /tmp/opencode-src/packages/opencode/dist -path '*/bin/opencode' -type f | head -n 1)" /usr/local/bin/opencode \
  && opencode --version \
  && rm -rf /tmp/opencode-src

RUN git clone --depth 1 --branch "${NANOBOT_GIT_REF}" "https://github.com/${NANOBOT_GIT_OWNER}/nanobot.git" /tmp/nanobot-src \
  && mv /tmp/nanobot-src "${NANOBOT_SRC_DIR}" \
  && python3 -m pip install --no-cache-dir "${NANOBOT_SRC_DIR}" \
  && cd "${NANOBOT_SRC_DIR}/webui" \
  && npm install

WORKDIR /workspace
COPY docker/nginx.conf /etc/nginx/nginx.conf
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY docker/git-askpass.sh /usr/local/bin/git-askpass.sh
RUN chmod +x /usr/local/bin/entrypoint.sh /usr/local/bin/git-askpass.sh \
  && mkdir -p /tmp/nginx-proxy-temp /tmp/nginx-client-temp /tmp/nginx-fastcgi-temp /tmp/nginx-uwsgi-temp /tmp/nginx-scgi-temp /tmp/service-logs

EXPOSE 80

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
