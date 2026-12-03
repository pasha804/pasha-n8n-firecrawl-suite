# Contributing to Pasha n8n + Firecrawl Automation Suite

1. Add new or updated workflow `.json` files to the appropriate numbered category directory (`00-firecrawl-flagship-workflows` through `18-specialized-integrations`).
2. Never commit real API keys, webhook secrets, credential IDs, or personal email addresses.
3. Run the validator & catalog generator before submitting a PR:

```bash
PYTHONPATH=scripts python -m unittest discover -s tests -v
python scripts/generate_catalog.py
```
