COMPOSE         := docker compose
COMPOSE_TLS     := docker compose -f docker-compose.yml -f docker-compose.tls.yml
E2E_SCRIPT      := bash tests/e2e.sh

.PHONY: build build-kbs build-plugin certs up up-tls down test test-tls logs

# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

build: build-kbs build-plugin

build-kbs:
	$(COMPOSE) build kbs

build-plugin:
	$(COMPOSE) build echo-plugin

# ---------------------------------------------------------------------------
# Certs (required for TLS targets)
# ---------------------------------------------------------------------------

certs:
	bash certs/gen-certs.sh

# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

up:
	$(COMPOSE) up -d

up-tls: certs
	$(COMPOSE_TLS) up -d

down:
	$(COMPOSE) down --remove-orphans

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

test: up
	$(E2E_SCRIPT)
	$(MAKE) down

test-tls: up-tls
	$(E2E_SCRIPT) --tls
	$(COMPOSE_TLS) down --remove-orphans

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

logs:
	$(COMPOSE) logs -f
