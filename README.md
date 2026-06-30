# Business Process Automation Demo

Streamlit demo of an orchestrated business process automation system covering onboarding, offboarding, access management, and SOPs across Asana, GoHighLevel, Google Workspace, 1Password, and Notion.

## What It Does

- **Onboarding wizard:** Enter new hire details, get a full automation plan across all tools
- **Access management:** Offboarding checklist with per-tool revocation steps
- **SOP library:** View and manage automated workflows with status tracking

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## With Claude API

Add your Anthropic API key in the sidebar to generate custom onboarding plans via Claude.  
Without a key, the app uses pre-built demo data from `sample_data/sample_company.json`.

## Production Stack

Orchestration via Make.com or Zapier. Claude API for checklist/SOP generation.  
Connected tools: Asana · GoHighLevel · Google Workspace · 1Password · Notion · Slack.
