FROM python:3.10-slim-bullseye

LABEL maintainer="ssti-lab" description="Hello-CTF SSTI-labs single-container (Jinja)"

ARG TTYD_VERSION=1.7.7
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        nginx \
        ca-certificates \
        curl \
        procps \
    && ARCH="$(dpkg --print-architecture)" \
    && case "$ARCH" in \
         amd64) TTYD_ASSET=x86_64 ;; \
         arm64) TTYD_ASSET=aarch64 ;; \
         *) echo "unsupported arch: $ARCH" >&2; exit 1 ;; \
       esac \
    && curl -fsSL -o /usr/local/bin/ttyd \
        "https://github.com/tsl0922/ttyd/releases/download/${TTYD_VERSION}/ttyd.${TTYD_ASSET}" \
    && chmod +x /usr/local/bin/ttyd \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /code

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY wsgi.py .
COPY app ./app
COPY templates ./templates
COPY static ./static
COPY config/nginx.conf /etc/nginx/nginx.conf
COPY service/docker-entrypoint.sh /docker-entrypoint.sh

RUN chmod +x /docker-entrypoint.sh \
    && mkdir -p /var/log/nginx

EXPOSE 80

ENTRYPOINT ["/docker-entrypoint.sh"]
