#!/usr/bin/env python3
"""
Validate all workflow JSONs in pasha-n8n-firecrawl-suite and generate docs/CATALOG.md.
Author: Muhammad Mubashar (https://github.com/pasha804)
"""

import argparse
import json
from pathlib import Path
import sys


CATEGORY_DESCRIPTIONS = {
    "00-firecrawl-flagship-workflows": "Firecrawl OSS Flagship Automations (/v1/scrape, /v1/crawl, /v1/map, /v1/extract)",
    "01-ai-research-rag-firecrawl": "AI Research, RAG & Web Data Analysis",
    "02-llm-agents-and-orchestration": "LLM Agents, Multi-Model Chains & Orchestration",
    "03-email-and-outreach-automation": "Email Triage, Cold Outreach & Auto-Responders",
    "04-social-media-and-content": "Social Media, Reels/TikTok & Content Publishing",
    "05-document-and-pdf-intelligence": "PDF Parsing, OCR & Document Intelligence",
    "06-telegram-bots-and-radars": "Telegram Bots & Executive Telemetry Radars",
    "07-whatsapp-crm-and-agents": "WhatsApp Smart CRM & Voice Agents",
    "08-google-workspace-pipelines": "Google Drive, Sheets & Docs Pipelines",
    "09-notion-knowledge-systems": "Notion Knowledge Bases & Competitor Research",
    "10-slack-secops-and-alerts": "Slack Alerts, SecOps & Support Ticketing",
    "11-discord-community-bots": "Discord Community Moderation & Summaries",
    "12-databases-and-vector-stores": "PostgreSQL, Supabase, Qdrant & Pinecone",
    "13-devops-and-self-hosting": "DevOps, Linux & Docker Automation",
    "14-hr-ats-and-recruitment": "HR Screening, ATS & Recruitment Pipelines",
    "15-airtable-ops-and-crm": "Airtable CRM & Operations Sync",
    "16-wordpress-seo-publishing": "WordPress SEO & Automated Publishing",
    "17-forms-and-lead-qualification": "Forms, Surveys & Lead Qualification",
    "18-specialized-integrations": "Specialized Integrations (Stripe, Cal.com, Zoom, etc.)",
}


def scan_suite(root: Path, verify_only: bool = False) -> tuple[int, int, list[str]]:
    errors: list[str] = []
    catalog_rows: list[str] = []
    category_counts: list[tuple[str, str, int, int]] = []
    total_workflows = 0
    total_firecrawl = 0

    for folder_name in sorted(CATEGORY_DESCRIPTIONS.keys()):
        folder = root / folder_name
        if not folder.exists():
            continue
        json_files = sorted(folder.glob("*.json"))
        fc_count = 0
        for jf in json_files:
            try:
                raw_text = jf.read_text(encoding="utf-8")
                data = json.loads(raw_text)
                if not isinstance(data.get("nodes"), list) or not isinstance(data.get("connections"), dict):
                    errors.append(f"Invalid n8n schema: {jf}")
                    continue
                if "avirago@" in raw_text or "enescingoz" in raw_text.lower():
                    errors.append(f"Unsanitized third-party artifact found in: {jf}")
            except Exception as exc:
                errors.append(f"JSON parse failure in {jf}: {exc}")
                continue

            has_fc = "firecrawl" in raw_text.lower() or "/v1/scrape" in raw_text or "/v1/extract" in raw_text
            if has_fc:
                fc_count += 1
                total_firecrawl += 1

            total_workflows += 1
            wf_name = str(data.get("name") or jf.stem).replace("|", "-")
            node_count = len(data["nodes"])
            fc_badge = "Firecrawl OSS" if has_fc else "Standard n8n"
            rel_link = f"../{folder_name}/{jf.name.replace(' ', '%20')}"
            catalog_rows.append(f"| `{folder_name}` | [{wf_name}]({rel_link}) | {node_count} | {fc_badge} |")

        category_counts.append((folder_name, CATEGORY_DESCRIPTIONS[folder_name], len(json_files), fc_count))

    if not verify_only:
        docs_dir = root / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)
        cat_md = [
            "# 📚 Complete Workflow Catalog\n",
            f"**Total Validated Workflows:** {total_workflows} | **Firecrawl-Enabled Workflows:** {total_firecrawl}\n",
            "## Category Summary\n",
            "| Category Folder | Description | Workflows | Firecrawl-Upgraded |",
            "| :--- | :--- | :---: | :---: |",
        ]
        for fname, desc, cnt, fc_cnt in category_counts:
            cat_md.append(f"| `{fname}` | {desc} | {cnt} | {fc_cnt} |")

        cat_md.extend(
            [
                "\n## All Workflows\n",
                "| Category | Workflow Name | Nodes | Engine |",
                "| :--- | :--- | :---: | :--- |",
                *catalog_rows,
            ]
        )
        (docs_dir / "CATALOG.md").write_text("\n".join(cat_md) + "\n", encoding="utf-8")

    return total_workflows, total_firecrawl, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    suite_root = Path(__file__).resolve().parent.parent
    total, fc, errs = scan_suite(suite_root, verify_only=args.verify_only)
    print(f"Validated {total} workflows ({fc} Firecrawl-enabled). Errors: {len(errs)}")
    if errs:
        for e in errs[:20]:
            print("ERROR:", e)
        sys.exit(1)
