# 🔥 Firecrawl OSS + n8n Integration Guide

This repository integrates the self-hosted **Firecrawl Open-Source Engine** (`firecrawl_oss`) directly into n8n workflows so you can scrape anti-bot sites, extract clean LLM-ready Markdown, map sitemaps, and pull structured JSON schemas at zero per-page cloud cost.

## Architecture Flow

```mermaid
flowchart LR
    N8N["n8n Workflow Node"] -->|"POST /v1/scrape"| API["Firecrawl OSS API (:3002)"]
    API --> PW["Playwright Render Service (:3000)"]
    PW --> CLEAN["Strip Header/Footer/Ads/Cookies (excludeTags)"]
    CLEAN --> MD["LLM-Ready Markdown + Links + JSON-LD"]
    MD --> N8N
```

## Supported Endpoints Used in This Suite

1. **`POST /v1/scrape`**: Fetches a single URL using headless rendering/anti-bot bypass, applies `onlyMainContent: true` and `excludeTags`, and returns clean Markdown + extracted links.
2. **`POST /v1/crawl`**: Recursively crawls multi-page documentation sites for Qdrant/Supabase RAG ingestion.
3. **`POST /v1/map`**: Discovers all internal URLs and topic pages on a domain for SEO audits.
4. **`POST /v1/extract`**: Extracts schema-validated JSON entities directly from web pages without brittle CSS selectors.

## Environment Variables
Configure in n8n (`.env` or Docker environment):
- `FIRECRAWL_API_URL`: `http://firecrawl-api:3002` (inside Docker) or `http://localhost:3002` (local)
- `FIRECRAWL_API_KEY`: `fc-local-oss` (or your Firecrawl Cloud key if using cloud API)
