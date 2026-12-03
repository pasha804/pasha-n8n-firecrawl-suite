# Notice & Upstream Attribution

This repository (`pasha-n8n-firecrawl-suite`) is authored, curated, sanitized, upgraded, and maintained by **Muhammad Mubashar** ([github.com/pasha804](https://github.com/pasha804)) under the **MIT License** (`LICENSE`).

## Original Engineering & Upgrades in This Repository
- **`00-firecrawl-flagship-workflows/`**: 10 original workflows engineered for self-hosted `firecrawl_oss` (`/v1/scrape`, `/v1/crawl`, `/v1/map`, `/v1/extract`).
- **`scripts/upgrade_templates.py` & `scripts/generate_catalog.py`**: Automated template validation, credential sanitization, Firecrawl upgrade injection, and catalog generation CLI.
- **`docker/docker-compose.yml`**: Unified self-hosted n8n + Firecrawl OSS + Playwright + Redis deployment stack.
- **Upgraded Scraper/RAG Templates**: Legacy HTTP/HTML workflows upgraded with Firecrawl OSS clean Markdown & `excludeTags` stripping rules.

## Community & Third-Party Workflow Notices
Portions of the general community n8n JSON catalog in categories `01` through `18` originated from open-source community examples (including MIT-licensed Magic Hour AI workflow examples and CC-BY-4.0 community-shared workflow patterns), which have been sanitized of hardcoded credentials and modernized for self-hosted deployment.
