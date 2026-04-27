# AI Tech Support Bot Prototype

A Dockerized Telegram bot that uses an LLM agent to:
- identify relevant product,
- pull frontend/backend repositories,
- inspect codebase,
- return customer-facing explanation plus developer fix guidance.

## Quick Start

1. Copy `.env.example` to `.env` and fill values.
2. Update `products.json` with your repos.
3. Ensure SSH key exists on host at `~/.ssh/id_rsa`.
4. Run:

```bash
docker compose up -d --build
```

5. Check logs:

```bash
docker compose logs -f
```
