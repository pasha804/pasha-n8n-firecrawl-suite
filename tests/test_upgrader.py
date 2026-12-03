import json
import unittest

from upgrade_templates import sanitize_and_upgrade_workflow, is_valid_n8n_workflow


SAMPLE_WORKFLOW = {
    "name": "Test Scraper",
    "nodes": [
        {
            "id": "1",
            "name": "OpenAI Chat Model",
            "type": "@n8n/n8n-nodes-langchain.lmChatOpenAi",
            "position": [100, 100],
            "parameters": {"model": "gpt-4o"},
            "credentials": {
                "openAiApi": {
                    "id": "Qp9mop4DylpfqiTH",
                    "name": "OpenAI (avirago@avirago.pl)",
                }
            },
        },
        {
            "id": "2",
            "name": "Get website",
            "type": "n8n-nodes-base.httpRequest",
            "position": [300, 100],
            "parameters": {"url": "https://example.com"},
        },
        {
            "id": "3",
            "name": "Convert HTML to Markdown",
            "type": "n8n-nodes-base.markdown",
            "position": [500, 100],
            "parameters": {"html": "={{ $json.data }}"},
        },
    ],
    "connections": {
        "Get website": {"main": [[{"node": "Convert HTML to Markdown", "type": "main", "index": 0}]]}
    },
}


class TestTemplateUpgrader(unittest.TestCase):
    def test_is_valid_n8n_workflow(self):
        self.assertTrue(is_valid_n8n_workflow(SAMPLE_WORKFLOW))
        self.assertFalse(is_valid_n8n_workflow({"not_nodes": []}))

    def test_sanitize_removes_emails_and_credential_ids(self):
        upgraded, stats = sanitize_and_upgrade_workflow(SAMPLE_WORKFLOW, category="01-ai-research-rag-firecrawl")
        creds = upgraded["nodes"][0]["credentials"]["openAiApi"]
        self.assertEqual(creds["id"], "CONFIGURE_IN_N8N")
        self.assertNotIn("avirago@avirago.pl", creds["name"])
        self.assertGreaterEqual(stats["sanitized_credentials"], 1)

    def test_upgrades_http_markdown_scraper_to_include_firecrawl_node(self):
        upgraded, stats = sanitize_and_upgrade_workflow(SAMPLE_WORKFLOW, category="01-ai-research-rag-firecrawl")
        node_names = [n["name"] for n in upgraded["nodes"]]
        self.assertTrue(any("Firecrawl" in name for name in node_names))
        self.assertTrue(stats["firecrawl_upgraded"])
        dumped = json.dumps(upgraded)
        self.assertIn("/v1/scrape", dumped)


if __name__ == "__main__":
    unittest.main()
