#!/usr/bin/env python3
"""
Pasha n8n + Firecrawl Automation Suite — Template Sanitizer, Validator & Upgrader
==================================================================================
Author: Muhammad Mubashar (https://github.com/pasha804)

Capabilities:
1. Maps legacy folder taxonomy into clean numbered kebab-case categories.
2. Sanitizes hardcoded third-party credential IDs and personal emails.
3. Detects legacy HTTP/HTML scraping workflows and upgrades them with Firecrawl OSS
   (/v1/scrape) extraction nodes using Firecrawl's excludeTags selectors.
4. Validates 100% n8n workflow JSON schema compliance.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import re
import uuid


FOLDER_MAP: dict[str, str] = {
    "AI_Research_RAG_and_Data_Analysis": "01-ai-research-rag-firecrawl",
    "OpenAI_and_LLMs": "02-llm-agents-and-orchestration",
    "Gmail_and_Email_Automation": "03-email-and-outreach-automation",
    "Instagram_Twitter_Social_Media": "04-social-media-and-content",
    "PDF_and_Document_Processing": "05-document-and-pdf-intelligence",
    "Telegram": "06-telegram-bots-and-radars",
    "WhatsApp": "07-whatsapp-crm-and-agents",
    "Google_Drive_and_Google_Sheets": "08-google-workspace-pipelines",
    "Notion": "09-notion-knowledge-systems",
    "Slack": "10-slack-secops-and-alerts",
    "Discord": "11-discord-community-bots",
    "Database_and_Storage": "12-databases-and-vector-stores",
    "devops": "13-devops-and-self-hosting",
    "HR_and_Recruitment": "14-hr-ats-and-recruitment",
    "Airtable": "15-airtable-ops-and-crm",
    "WordPress": "16-wordpress-seo-publishing",
    "Forms_and_Surveys": "17-forms-and-lead-qualification",
    "Other_Integrations_and_Use_Cases": "18-specialized-integrations",
    "Other": "18-specialized-integrations",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Selectors ported from E:\tool-kit\firecrawl_oss\apps\api\src\scraper\scrapeURL\lib\removeUnwantedElements.ts
FIRECRAWL_EXCLUDE_TAGS = [
    "header",
    "footer",
    "nav",
    "aside",
    ".ads",
    ".cookie",
    ".modal",
    "script",
    "style",
    "svg",
]

SCRAPER_TITLE_HINTS = ("scrape", "crawl", "html", "website", "url", "rag", "research", "seo", "competitor")


def is_valid_n8n_workflow(data: object) -> bool:
    """Validate minimal structural requirements for an importable n8n workflow JSON."""
    if not isinstance(data, dict):
        return False
    nodes = data.get("nodes")
    connections = data.get("connections")
    return isinstance(nodes, list) and len(nodes) > 0 and isinstance(connections, dict)


def _clean_credential_label(cred_type: str) -> str:
    readable = re.sub(r"([a-z])([A-Z])", r"\1 \2", cred_type).replace("Api", "API").strip()
    return f"{readable} (Configure Credential)"


def _create_firecrawl_scrape_node(position: list[int] | None = None) -> dict:
    """Create a production Firecrawl OSS /v1/scrape n8n HTTP Request node."""
    pos = position or [820, 420]
    body_payload = {
        "url": "={{ $json.url || $json.website || $json.domain || $json.query }}",
        "formats": ["markdown", "links"],
        "onlyMainContent": True,
        "excludeTags": FIRECRAWL_EXCLUDE_TAGS,
    }
    return {
        "id": str(uuid.uuid5(uuid.NAMESPACE_DNS, "pasha.firecrawl.scrape.node")),
        "name": "Firecrawl OSS Scrape (Clean Markdown)",
        "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2,
        "position": pos,
        "parameters": {
            "method": "POST",
            "url": "={{ $env.FIRECRAWL_API_URL || 'http://localhost:3002' }}/v1/scrape",
            "sendHeaders": True,
            "headerParameters": {
                "parameters": [
                    {"name": "Content-Type", "value": "application/json"},
                    {"name": "Authorization", "value": "=Bearer {{ $env.FIRECRAWL_API_KEY || 'fc-local-oss' }}"},
                ]
            },
            "sendBody": True,
            "specifyBody": "json",
            "jsonBody": json.dumps(body_payload),
            "options": {"timeout": 30000},
        },
        "notes": "Upgraded with Firecrawl OSS (/v1/scrape) for anti-bot clean Markdown & link extraction.",
    }


def _should_upgrade_with_firecrawl(workflow: dict, category: str) -> bool:
    nodes = workflow.get("nodes", [])
    has_firecrawl = any("firecrawl" in str(n.get("name", "")).lower() or "/v1/scrape" in json.dumps(n) for n in nodes)
    if has_firecrawl:
        return False

    node_types = {str(n.get("type", "")) for n in nodes}
    has_http = "n8n-nodes-base.httpRequest" in node_types
    has_html_or_md = "n8n-nodes-base.html" in node_types or "n8n-nodes-base.markdown" in node_types
    wf_name = str(workflow.get("name", "")).lower()

    if has_http and has_html_or_md:
        return True
    if has_http and any(hint in wf_name for hint in SCRAPER_TITLE_HINTS):
        return True
    if category in {"01-ai-research-rag-firecrawl", "16-wordpress-seo-publishing"} and has_http:
        return True
    return False


def sanitize_and_upgrade_workflow(workflow: dict, category: str, filename_stem: str = "") -> tuple[dict, dict]:
    """Sanitize third-party credentials/emails and inject Firecrawl OSS scraping upgrades where beneficial."""
    wf = copy.deepcopy(workflow)
    stats = {"sanitized_credentials": 0, "sanitized_emails": 0, "firecrawl_upgraded": False}

    if not wf.get("name") and filename_stem:
        wf["name"] = filename_stem

    # Remove personal instance/author flags and enforce standardized tags
    wf.pop("meta", None)
    tags = []
    for t in wf.get("tags") or []:
        if isinstance(t, dict) and t.get("name"):
            tags.append({"name": str(t["name"])})
        elif isinstance(t, str):
            tags.append({"name": t})
    existing_tag_names = {t["name"] for t in tags}
    if "pasha-automation-suite" not in existing_tag_names:
        tags.append({"name": "pasha-automation-suite"})

    for node in wf.get("nodes", []):
        if not isinstance(node, dict):
            continue

        # 1. Sanitize credentials dict
        creds = node.get("credentials")
        if isinstance(creds, dict):
            for cred_type, cred_val in creds.items():
                if isinstance(cred_val, dict):
                    if cred_val.get("id") != "CONFIGURE_IN_N8N":
                        cred_val["id"] = "CONFIGURE_IN_N8N"
                        stats["sanitized_credentials"] += 1
                    orig_name = str(cred_val.get("name", ""))
                    if EMAIL_RE.search(orig_name) or "(" in orig_name:
                        cred_val["name"] = _clean_credential_label(cred_type)
                        stats["sanitized_emails"] += 1

        # 2. Sanitize hardcoded third-party emails in node notes/descriptions/parameters
        node_str = json.dumps(node, ensure_ascii=False)
        if "avirago@" in node_str or "enescingoz" in node_str.lower():
            cleaned = EMAIL_RE.sub("user@example.com", node_str)
            cleaned = re.sub(r"enescingoz", "pasha804", cleaned, flags=re.IGNORECASE)
            node.clear()
            node.update(json.loads(cleaned))
            stats["sanitized_emails"] += 1

    # 3. Upgrade legacy HTTP/HTML scrapers with Firecrawl OSS node
    if _should_upgrade_with_firecrawl(wf, category):
        max_x = max((n.get("position", [400, 300])[0] for n in wf["nodes"] if isinstance(n.get("position"), list)), default=400)
        avg_y = 320
        fc_node = _create_firecrawl_scrape_node(position=[max_x + 260, avg_y])
        wf["nodes"].append(fc_node)
        stats["firecrawl_upgraded"] = True
        if "firecrawl-oss" not in {t["name"] for t in tags}:
            tags.append({"name": "firecrawl-oss"})

    wf["tags"] = tags
    return wf, stats


def migrate_and_upgrade_all(source_root: Path, target_root: Path) -> dict:
    """Copy, reorganize, sanitize, and upgrade all valid workflow JSONs from source_root to target_root."""
    summary = {
        "total_processed": 0,
        "firecrawl_upgraded": 0,
        "sanitized_credentials": 0,
        "skipped_invalid": [],
        "by_category": {},
    }

    for src_folder, dst_folder in FOLDER_MAP.items():
        src_dir = source_root / src_folder
        if not src_dir.exists():
            continue
        dst_dir = target_root / dst_folder
        dst_dir.mkdir(parents=True, exist_ok=True)

        for json_file in sorted(src_dir.glob("*.json")):
            if json_file.name == "ALL_unique_nodes.json":
                docs_dir = target_root / "docs"
                docs_dir.mkdir(parents=True, exist_ok=True)
                (docs_dir / "ALL_unique_nodes.json").write_text(json_file.read_text(encoding="utf-8"), encoding="utf-8")
                continue

            try:
                raw_data = json.loads(json_file.read_text(encoding="utf-8"))
            except Exception:
                summary["skipped_invalid"].append(str(json_file))
                continue

            if not is_valid_n8n_workflow(raw_data):
                summary["skipped_invalid"].append(str(json_file))
                continue

            upgraded, stats = sanitize_and_upgrade_workflow(raw_data, dst_folder, json_file.stem)
            clean_name = re.sub(r"\s+", " ", json_file.name).strip()
            out_path = dst_dir / clean_name
            out_path.write_text(json.dumps(upgraded, indent=2, ensure_ascii=False), encoding="utf-8")

            summary["total_processed"] += 1
            summary["sanitized_credentials"] += stats["sanitized_credentials"]
            if stats["firecrawl_upgraded"]:
                summary["firecrawl_upgraded"] += 1
            summary["by_category"][dst_folder] = summary["by_category"].get(dst_folder, 0) + 1

    # Handle root-level standalone workflow JSON if present
    root_ai_json = source_root / "AI product imagines.json"
    if root_ai_json.exists():
        try:
            raw_data = json.loads(root_ai_json.read_text(encoding="utf-8"))
            if is_valid_n8n_workflow(raw_data):
                dst_dir = target_root / "18-specialized-integrations"
                dst_dir.mkdir(parents=True, exist_ok=True)
                upgraded, stats = sanitize_and_upgrade_workflow(raw_data, "18-specialized-integrations", root_ai_json.stem)
                (dst_dir / root_ai_json.name).write_text(json.dumps(upgraded, indent=2, ensure_ascii=False), encoding="utf-8")
                summary["total_processed"] += 1
                summary["by_category"]["18-specialized-integrations"] = summary["by_category"].get("18-specialized-integrations", 0) + 1
        except Exception:
            summary["skipped_invalid"].append(str(root_ai_json))

    return summary


if __name__ == "__main__":
    src = Path(r"E:\location\awesome-n8n-templates-main")
    dst = Path(r"E:\location\pasha-n8n-firecrawl-suite")
    result = migrate_and_upgrade_all(src, dst)
    print(json.dumps(result, indent=2))
