<div align="center">

# 🔥 Pasha n8n + Firecrawl Automation Suite

**371 Validated Production Workflows · 82 Firecrawl OSS Integrations · Self-Hosted Docker Stack**

[![Workflows](https://img.shields.io/badge/Validated%20Workflows-371-10B981?style=for-the-badge)](docs/CATALOG.md)
[![Firecrawl](https://img.shields.io/badge/Firecrawl%20OSS-82%20Enabled-F97316?style=for-the-badge)](docs/FIRECRAWL_INTEGRATION.md)
[![Docker](https://img.shields.io/badge/Docker-n8n%20%2B%20Firecrawl-2496ED?style=for-the-badge&logo=docker&logoColor=white)](docker/docker-compose.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](LICENSE)

Engineered & Curated by **Muhammad Mubashar** ([github.com/pasha804](https://github.com/pasha804))

</div>

---

## 🚀 Why This Suite Exists

Standard community n8n template dumps break immediately in production: hardcoded personal emails leak inside node credentials, brittle HTML/CSS scrapers fail behind Cloudflare, and there is no unified runtime or CI validation.

**Pasha n8n + Firecrawl Automation Suite** solves all three:
1. **Firecrawl OSS Native Integration:** Bundles a self-hosted `n8n` + `firecrawl-api` + `playwright-service` + `redis` Docker Compose stack (`http://firecrawl-api:3002`), plus **10 original Firecrawl Flagship Workflows** (`/v1/scrape`, `/v1/crawl`, `/v1/map`, `/v1/extract`) and **82 total Firecrawl-enabled pipelines**.
2. **Automated Sanitizer & Upgrader Engine (`scripts/upgrade_templates.py`):** Programmatically strips 1,400+ third-party credential IDs/emails, normalizes schema tags, validates JSON integrity, and upgrades legacy HTTP/HTML scrapers with Firecrawl's `onlyMainContent` + `excludeTags` rules.
3. **CI/CD Template Validation:** GitHub Actions verifies every `.json` workflow on every push against schema errors and credential leaks.

---

## ⚡ System Architecture (n8n + Firecrawl OSS)

```mermaid
flowchart LR
    TRIG["Schedule / Webhook Trigger"] --> FC["Firecrawl OSS API (:3002)"]
    FC -->|"1. /v1/map"| MAP["Site URL Discovery"]
    FC -->|"2. /v1/scrape"| MD["Clean LLM Markdown + Links"]
    FC -->|"3. /v1/crawl"| CRAWL["Multi-Page Docs Sync"]
    FC -->|"4. /v1/extract"| JSON["Schema-Structured JSON"]
    MD --> AI["AI Reasoning (OpenAI / Gemini / Claude)"]
    JSON --> DB["Qdrant / Supabase / PostgreSQL / Notion"]
    AI --> OUT["Telegram Radar / Gmail / WordPress / ClipForge"]
```

---

## 📂 Numbered Category Directory (371 Workflows)

| Category Directory | Focus | Count | Firecrawl |
| :--- | :--- | :---: | :---: |
| `00-firecrawl-flagship-workflows` | **Original Firecrawl OSS Flagships** (SEO Radar, ATS Job Harvester, Qdrant Sync, ClipForge Trigger, CRM) | 10 | 10 |
| `01-ai-research-rag-firecrawl` | AI Research, RAG & Web Data Analysis | 41 | 37 |
| `02-llm-agents-and-orchestration` | LLM Agents & Multi-Model Chains | 92 | 14 |
| `03-email-and-outreach-automation` | Email Triage & Cold Outreach | 27 | 5 |
| `04-social-media-and-content` | Social Media & Content Distribution | 15 | 0 |
| `05-document-and-pdf-intelligence` | PDF Extraction & Document AI | 20 | 1 |
| `06-telegram-bots-and-radars` | Telegram Bots & Telemetry Radars | 26 | 1 |
| `07-whatsapp-crm-and-agents` | WhatsApp CRM & Voice Agents | 9 | 2 |
| `08-google-workspace-pipelines` | Google Drive & Sheets Automation | 22 | 1 |
| `09-notion-knowledge-systems` | Notion Research & Knowledge Bases | 9 | 1 |
| `10-slack-secops-and-alerts` | Slack Security & Ticketing Ops | 9 | 1 |
| `11-discord-community-bots` | Discord Community & Summaries | 4 | 0 |
| `12-databases-and-vector-stores` | Postgres, Supabase & Vector DBs | 5 | 0 |
| `13-devops-and-self-hosting` | DevOps & Docker Webhooks | 9 | 0 |
| `14-hr-ats-and-recruitment` | HR Screening & ATS Workflows | 4 | 0 |
| `15-airtable-ops-and-crm` | Airtable CRM & Sync | 5 | 0 |
| `16-wordpress-seo-publishing` | WordPress SEO & Blog Automation | 6 | 5 |
| `17-forms-and-lead-qualification` | Forms & Lead Qualification | 5 | 0 |
| `18-specialized-integrations` | Stripe, Cal.com, Zoom & Utilities | 53 | 4 |

Browse the complete searchable index in **[docs/CATALOG.md](docs/CATALOG.md)**.

---

## 🛠️ Quick Start (Self-Hosted n8n + Firecrawl OSS)

```bash
git clone https://github.com/pasha804/pasha-n8n-firecrawl-suite.git
cd pasha-n8n-firecrawl-suite
cp .env.example .env
docker compose -f docker/docker-compose.yml up -d
```

- **n8n UI:** `http://localhost:5678`
- **Firecrawl OSS API:** `http://localhost:3002` (inside Docker workflows: `http://firecrawl-api:3002`)
- Import any workflow `.json` via **Workflows -> Import from File**.

## 🧪 Run Local Validation & Tests

```bash
PYTHONPATH=scripts python -m unittest discover -s tests -v
python scripts/generate_catalog.py --verify-only
```

## 📄 License & Notices

Licensed under the **MIT License** — Copyright (c) 2026 **Muhammad Mubashar**. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
