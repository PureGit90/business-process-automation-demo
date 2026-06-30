# Business Process Automation — Workflow

```mermaid
graph LR
    A["Trigger: New hire form submitted\nor HR notifies Operations"] --> B["Input: Employee details\nRole · Dept · Start date\nManager · Employment type"]
    B --> C["Process: Orchestration layer\nMake / Zapier routes tasks\nto each connected tool"]
    C --> D["Output: Asana tasks created\nGHL contact + sequences\nGoogle Workspace provisioned\n1Password access granted\nNotion docs generated\nEmails queued"]
    D --> E["Verify: Checklist tracked in Notion\nAll steps confirmed\nAudit trail logged"]
```

## Automation Map

| Process | Tools Involved | Trigger |
|---------|---------------|---------|
| New hire onboarding | Asana + GHL + Google + 1Password + Notion | HR form submitted |
| Offboarding | Google + 1Password + Asana + GHL + Slack | Manager notifies Operations |
| Campaign launch | GHL + Asana + Notion | Tag added in GHL |
| Proposal approval | Notion + Slack + Asana | Draft submitted |
| Access review | 1Password + Notion | Monthly cron |
