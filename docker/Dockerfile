FROM node:22-bookworm-slim AS node

FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/workspace/src \
    VIRTUAL_ENV=/opt/venv \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        gosu \
        libstdc++6 \
        procps \
    && rm -rf /var/lib/apt/lists/*

RUN curl -sSL https://ngrok-agent.s3.amazonaws.com/ngrok.asc \
        -o /etc/apt/trusted.gpg.d/ngrok.asc \
    && echo "deb https://ngrok-agent.s3.amazonaws.com buster main" \
        > /etc/apt/sources.list.d/ngrok.list \
    && apt-get update && apt-get install -y --no-install-recommends ngrok \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm

RUN npm install -g @anthropic-ai/claude-code && npm cache clean --force

RUN pip install --no-cache-dir uv

RUN useradd --create-home --uid 1000 --shell /bin/bash agent \
    && mkdir -p /claude-auth /repo /workspace /opt/venv \
    && chown agent:agent /claude-auth /workspace /opt/venv

WORKDIR /workspace
COPY --chown=agent:agent pyproject.toml uv.lock ./
RUN gosu agent uv sync --frozen --no-install-project \
    && gosu agent cp uv.lock /opt/venv/uv.lock.stamp \
    && rm pyproject.toml uv.lock

COPY --chown=agent:agent docker/settings.json /home/agent/.claude/settings.json
COPY docker/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh \
    && printf '%s\n' \
        'export PS1="ai-app:\w\$ "' \
        'alias ll="ls -alF"' \
        '[ -f ~/.git-env ] && . ~/.git-env' \
        >> /home/agent/.bashrc

EXPOSE 2024 4040 5002
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["claude"]
