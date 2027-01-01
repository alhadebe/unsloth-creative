# syntax=docker/dockerfile:1
# SPDX-License-Identifier: AGPL-3.0-only
# First edition deliberately inherits upstream's proven CUDA runtime.
ARG BASE_IMAGE
FROM ${BASE_IMAGE} AS frontend-builder
USER root
WORKDIR /tmp/creative
COPY scripts/apply_overlay.py scripts/
COPY overlay/ overlay/
COPY .generated/upstream-files.sha256 /tmp/upstream-files.sha256
RUN set -eux; \
    SRC=/opt/unsloth-studio-app/src; \
    cd "$SRC"; sha256sum -c /tmp/upstream-files.sha256; \
    python3 /tmp/creative/scripts/apply_overlay.py "$SRC" --output /tmp/creative-overlay; \
    cp -a /tmp/creative-overlay/. "$SRC/"; \
    cd "$SRC/studio/frontend"; \
    if [ -x /opt/unsloth-studio-app/node/bin/npm ]; then \
      export PATH="/opt/unsloth-studio-app/node/bin:$PATH"; \
    elif [ -x /opt/unsloth-studio/node/bin/npm ]; then \
      export PATH="/opt/unsloth-studio/node/bin:$PATH"; \
    fi; \
    node --version; npm --version; \
    npm ci --strict-allow-scripts --no-fund --no-audit; \
    npm run build; test -s dist/index.html; \
    python3 -m py_compile "$SRC/studio/backend/main.py" "$SRC/studio/backend/creative_policy.py"

FROM ${BASE_IMAGE}
ARG UPSTREAM_COMMIT
ARG OVERLAY_COMMIT
ARG BASE_IMAGE
LABEL org.opencontainers.image.title="Unsloth Creative (unofficial)" \
    org.opencontainers.image.source="https://github.com/alhadebe/unsloth-creative" \
    org.opencontainers.image.revision="${OVERLAY_COMMIT}" \
    org.opencontainers.image.licenses="Apache-2.0 AND AGPL-3.0-only" \
    io.unsloth-creative.upstream.commit="${UPSTREAM_COMMIT}" \
    io.unsloth-creative.upstream.image="${BASE_IMAGE}"
USER root
# Remove the old assets before copying the newly built frontend.
RUN rm -rf /opt/unsloth-studio-app/src/studio/frontend/dist
COPY --from=frontend-builder /tmp/creative-overlay/ /opt/unsloth-studio-app/src/
COPY --from=frontend-builder /opt/unsloth-studio-app/src/studio/frontend/dist/ /opt/unsloth-studio-app/src/studio/frontend/dist/
COPY docker/creative-launch.sh /usr/local/bin/creative-launch
COPY docker/creative-password.sh /usr/local/bin/creative-password
COPY docker/managed-update.sh /usr/local/bin/unsloth-studio-update
COPY docker/supervisord.conf /etc/supervisor/supervisord.conf
COPY LICENSE LICENSE.Apache-2.0 NOTICE NOTICE.upstream .generated/build-info.json /usr/share/unsloth-creative/
RUN chmod 0755 /usr/local/bin/creative-launch /usr/local/bin/creative-password /usr/local/bin/unsloth-studio-update \
    && printf '%s\n' ghcr.io/alhadebe/unsloth-creative > /etc/unsloth-studio-image
ENV UNSLOTH_SKIP_NOTEBOOK_SYNC=1 \
    UNSLOTH_SKIP_NOTEBOOK_VIEW=1 \
    UNSLOTH_DISABLE_UPDATE_CHECK=1 \
    UNSLOTH_STUDIO_PORT=8000
# The base image's GPU preflight and home linker remain in use.
# Inherited EXPOSE metadata may still advertise 8888/22; no services listen there.
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s --retries=5 \
    CMD curl --fail --silent --max-time 4 http://127.0.0.1:${UNSLOTH_STUDIO_PORT}/api/health >/dev/null || exit 1
CMD ["/usr/local/bin/creative-launch"]
