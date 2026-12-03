#!/usr/bin/env python3
"""Generate 10 Flagship Firecrawl OSS + n8n Workflows for 00-firecrawl-flagship-workflows/."""

import json
from pathlib import Path
import uuid


FIRECRAWL_EXCLUDE_TAGS = [
    "header", "footer", "nav", "aside", ".ads", ".cookie", ".modal", "script", "style", "svg"
]


def _uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"pasha.flagship.{seed}"))


def build_flagship_workflow(
    slug: str,
    title: str,
    trigger_type: str,
    firecrawl_endpoint: str,
    firecrawl_body: dict,
    ai_system_prompt: str,
    sink_node_name: str,
    sink_node_type: str,
    sink_params: dict,
    sticky_note: str,
) -> dict:
    trig_id = _uid(f"{slug}.trigger")
    fc_id = _uid(f"{slug}.firecrawl")
    ai_id = _uid(f"{slug}.ai")
    sink_id = _uid(f"{slug}.sink")
    note_id = _uid(f"{slug}.note")

    if trigger_type == "schedule":
        trigger_node = {
            "id": trig_id,
            "name": "Schedule Trigger (Every 6h)",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [200, 300],
            "parameters": {"rule": {"interval": [{"field": "hours", "hoursInterval": 6}]}},
        }
    else:
        trigger_node = {
            "id": trig_id,
            "name": "Webhook Trigger",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 2,
            "position": [200, 300],
            "parameters": {"path": slug, "httpMethod": "POST", "responseMode": "onReceived"},
        }

    fc_node = {
        "id": fc_id,
        "name": f"Firecrawl OSS ({firecrawl_endpoint})",
        "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2,
        "position": [480, 300],
        "parameters": {
            "method": "POST",
            "url": f"={{{{ $env.FIRECRAWL_API_URL || 'http://localhost:3002' }}}}{firecrawl_endpoint}",
            "sendHeaders": True,
            "headerParameters": {
                "parameters": [
                    {"name": "Content-Type", "value": "application/json"},
                    {"name": "Authorization", "value": "=Bearer {{ $env.FIRECRAWL_API_KEY || 'fc-local-oss' }}"},
                ]
            },
            "sendBody": True,
            "specifyBody": "json",
            "jsonBody": json.dumps(firecrawl_body),
            "options": {"timeout": 45000},
        },
    }

    ai_node = {
        "id": ai_id,
        "name": "AI Reasoning & Synthesis",
        "type": "@n8n/n8n-nodes-langchain.chainLlm",
        "typeVersion": 1.4,
        "position": [760, 300],
        "parameters": {
            "promptType": "define",
            "text": f"{ai_system_prompt}\n\nExtracted Firecrawl Payload:\n={{{{ JSON.stringify($json.data || $json) }}}}",
        },
    }

    sink_node = {
        "id": sink_id,
        "name": sink_node_name,
        "type": sink_node_type,
        "typeVersion": 1,
        "position": [1040, 300],
        "parameters": sink_params,
    }

    note_node = {
        "id": note_id,
        "name": "Architecture Note",
        "type": "n8n-nodes-base.stickyNote",
        "typeVersion": 1,
        "position": [180, 80],
        "parameters": {
            "width": 980,
            "height": 160,
            "content": f"## {title}\n**Author:** Muhammad Mubashar (pasha804)\n{sticky_note}",
        },
    }

    trig_name = trigger_node["name"]
    fc_name = fc_node["name"]
    ai_name = ai_node["name"]

    return {
        "name": title,
        "nodes": [note_node, trigger_node, fc_node, ai_node, sink_node],
        "connections": {
            trig_name: {"main": [[{"node": fc_name, "type": "main", "index": 0}]]},
            fc_name: {"main": [[{"node": ai_name, "type": "main", "index": 0}]]},
            ai_name: {"main": [[{"node": sink_node_name, "type": "main", "index": 0}]]},
        },
        "active": False,
        "settings": {"executionOrder": "v1"},
        "tags": [
            {"name": "pasha-automation-suite"},
            {"name": "firecrawl-oss"},
            {"name": "flagship"},
        ],
    }


FLAGSHIP_SPECS = [
    (
        "01-firecrawl-competitor-seo-radar",
        "Firecrawl Competitor SEO & JSON-LD Radar",
        "schedule",
        "/v1/scrape",
        {"url": "={{ $json.competitor_url || 'https://example.com' }}", "formats": ["markdown", "links"], "onlyMainContent": True, "excludeTags": FIRECRAWL_EXCLUDE_TAGS},
        "Compare competitor H1/H2 hierarchy, schema markup, and focus keywords. Output an executive SEO gap brief.",
        "Dispatch Telegram SEO Alert",
        "n8n-nodes-base.telegram",
        {"chatId": "={{ $env.TELEGRAM_CHAT_ID }}", "text": "={{ $json.text }}"},
        "Replaces fragile DOM parsers with Firecrawl OSS /v1/scrape + excludeTags for automated competitor SEO monitoring.",
    ),
    (
        "02-firecrawl-autonomous-job-harvester-ats",
        "Firecrawl Autonomous Job Board Harvester & ATS Outreach",
        "schedule",
        "/v1/extract",
        {"urls": ["https://boards.greenhouse.io/example"], "prompt": "Extract open Full-Stack and AI Engineer roles, location, salary, and application email."},
        "Score role relevance against candidate ATS profile and draft a concise Google X-Y-Z cold outreach pitch.",
        "Create Gmail Outreach Draft",
        "n8n-nodes-base.gmail",
        {"resource": "draft", "operation": "create", "subject": "Application: Full-Stack AI Engineer", "message": "={{ $json.text }}"},
        "Integrates Pasha Hunt career automation with Firecrawl structured /v1/extract for zero-maintenance ATS job harvesting.",
    ),
    (
        "03-firecrawl-docs-to-qdrant-rag-sync",
        "Firecrawl Documentation Crawler to Qdrant RAG Vector Sync",
        "webhook",
        "/v1/crawl",
        {"url": "={{ $json.docs_url || 'https://docs.n8n.io' }}", "limit": 50, "scrapeOptions": {"formats": ["markdown"], "onlyMainContent": True}},
        "Chunk crawled Markdown into clean semantic sections with source URL metadata for vector embedding ingestion.",
        "Upsert to Qdrant Vector Store",
        "n8n-nodes-base.httpRequest",
        {"method": "PUT", "url": "={{ $env.QDRANT_URL || 'http://localhost:6333' }}/collections/docs/points"},
        "Automates continuous documentation knowledge sync using Firecrawl /v1/crawl into Qdrant RAG collections.",
    ),
    (
        "04-firecrawl-youtube-trend-to-clipforge",
        "Firecrawl Viral Gaming Trend Radar to ClipForge Webhook",
        "schedule",
        "/v1/scrape",
        {"url": "https://www.youtube.com/gaming", "formats": ["markdown", "links"], "onlyMainContent": True},
        "Identify top viral livestream VOD URLs with high engagement momentum and format a ClipForge job payload.",
        "Trigger ClipForge Render Pipeline",
        "n8n-nodes-base.httpRequest",
        {"method": "POST", "url": "={{ $env.CLIPFORGE_WEBHOOK_URL || 'http://localhost:8080/render' }}"},
        "Bridges Firecrawl trend discovery directly into ClipForge AutoPublisher for autonomous viral clipping.",
    ),
    (
        "05-firecrawl-lead-enrichment-crm",
        "Firecrawl B2B Company & Leadership Lead Enrichment CRM",
        "webhook",
        "/v1/extract",
        {"urls": ["={{ $json.company_website }}"], "prompt": "Extract company summary, pricing model, tech stack, and social links."},
        "Synthesize an enriched B2B account dossier with personalized outreach angles.",
        "Upsert Notion Lead CRM",
        "n8n-nodes-base.notion",
        {"resource": "databasePage", "operation": "create"},
        "Enriches inbound leads using Firecrawl /v1/extract schema parsing and pushes directly to Notion CRM.",
    ),
    (
        "06-firecrawl-price-changelog-monitor",
        "Firecrawl SaaS Pricing & Changelog Diff Alerter",
        "schedule",
        "/v1/scrape",
        {"url": "={{ $json.pricing_url || 'https://example.com/pricing' }}", "formats": ["markdown"], "onlyMainContent": True},
        "Detect pricing tier changes, new AI features, or SLA modifications and summarize executive impact.",
        "Post Alert to Slack Channel",
        "n8n-nodes-base.slack",
        {"channel": "#competitive-intel", "text": "={{ $json.text }}"},
        "Tracks competitor pricing and release changelogs via scheduled Firecrawl Markdown snapshots.",
    ),
    (
        "07-firecrawl-programmatic-seo-wordpress",
        "Firecrawl SERP Research to Programmatic WordPress Drafts",
        "webhook",
        "/v1/map",
        {"url": "={{ $json.target_site }}", "search": "={{ $json.topic }}"},
        "Generate an original, source-grounded SEO blog post outline, meta description, and JSON-LD FAQ block.",
        "Create WordPress Draft Post",
        "n8n-nodes-base.wordpress",
        {"operation": "create", "title": "={{ $json.topic }}", "content": "={{ $json.text }}"},
        "Uses Firecrawl /v1/map to inspect topic clusters and automate structured WordPress SEO publishing.",
    ),
    (
        "08-firecrawl-brand-backlink-auditor",
        "Firecrawl Automated Backlink & Directory Health Auditor",
        "schedule",
        "/v1/scrape",
        {"url": "={{ $json.directory_url }}", "formats": ["links", "markdown"], "onlyMainContent": False},
        "Verify whether canonical links to pashatools.com are live, dofollow, and properly indexed.",
        "Append Audit Row to Google Sheets",
        "n8n-nodes-base.googleSheets",
        {"operation": "append", "sheetName": "BacklinkAudits"},
        "Complements tool-kit backlink automation by verifying live directory links via Firecrawl /v1/scrape.",
    ),
    (
        "09-firecrawl-github-release-digest",
        "Firecrawl OSS Release Notes & AI Repo Digest",
        "schedule",
        "/v1/scrape",
        {"url": "https://github.com/firecrawl/firecrawl/releases", "formats": ["markdown"], "onlyMainContent": True},
        "Summarize breaking changes, new API parameters, and upgrade actions for engineering teams.",
        "Send Discord Engineering Digest",
        "n8n-nodes-base.discord",
        {"content": "={{ $json.text }}"},
        "Delivers automated OSS dependency and AI framework release summaries to engineering Discord servers.",
    ),
    (
        "10-firecrawl-web-portal-to-sheets-etl",
        "Firecrawl Dynamic Portal Extractor to PostgreSQL & Sheets ETL",
        "webhook",
        "/v1/extract",
        {"urls": ["={{ $json.portal_url }}"], "prompt": "Extract structured catalog items: title, category, price, availability, and URL."},
        "Validate extracted schema records, normalize currency fields, and output clean JSON array rows.",
        "Insert Rows into PostgreSQL",
        "n8n-nodes-base.postgres",
        {"operation": "insert", "table": "scraped_catalog"},
        "Zero-selector web ETL powered by Firecrawl /v1/extract into PostgreSQL for analytics dashboards.",
    ),
]


def generate_flagships(target_dir: Path) -> int:
    target_dir.mkdir(parents=True, exist_ok=True)
    for spec in FLAGSHIP_SPECS:
        slug = spec[0]
        wf = build_flagship_workflow(*spec)
        out = target_dir / f"{slug}.json"
        out.write_text(json.dumps(wf, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(FLAGSHIP_SPECS)


if __name__ == "__main__":
    out_dir = Path(r"E:\location\pasha-n8n-firecrawl-suite\00-firecrawl-flagship-workflows")
    count = generate_flagships(out_dir)
    print(f"Generated {count} flagship Firecrawl + n8n workflows in {out_dir}")
