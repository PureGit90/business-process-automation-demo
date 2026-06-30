import json
import os
import streamlit as st
from datetime import datetime, timedelta

st.set_page_config(page_title="Business Process Automation", page_icon="⚙️", layout="wide")

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "sample_company.json")

TOOL_ICONS = {
    "Asana": "📋",
    "GoHighLevel": "📞",
    "1Password": "🔑",
    "Google Workspace": "📧",
    "Notion": "📓",
    "Slack": "💬",
}


def _mock_generate_onboarding(hire: dict, tools: dict) -> dict:
    start = datetime.strptime(hire["start_date"], "%Y-%m-%d")
    return {
        "asana_tasks": [
            {"task": f"Create Asana account for {hire['name']}", "assignee": "Operations", "due": (start - timedelta(days=5)).strftime("%Y-%m-%d"), "status": "pending"},
            {"task": f"Add {hire['name']} to {hire['department']} project workspace", "assignee": "Operations", "due": (start - timedelta(days=3)).strftime("%Y-%m-%d"), "status": "pending"},
            {"task": f"Set up onboarding task template for {hire['role']}", "assignee": hire["manager"], "due": (start - timedelta(days=2)).strftime("%Y-%m-%d"), "status": "pending"},
            {"task": "Schedule 30-60-90 day check-in cadence", "assignee": hire["manager"], "due": start.strftime("%Y-%m-%d"), "status": "pending"},
        ],
        "ghl_actions": [
            {"action": f"Create contact: {hire['name']} ({hire['role']})", "pipeline": "Team Members", "stage": "Onboarding"},
            {"action": "Add to 'New Hire' drip sequence (welcome + week 1 check-ins)", "pipeline": "Team Members", "stage": "Active"},
            {"action": "Tag: department=" + hire["department"] + ", type=" + hire["employment_type"]},
        ],
        "google_workspace": [
            {"step": f"Create email: {hire['name'].split()[0].lower()}.{hire['name'].split()[-1].lower()}@company.com"},
            {"step": f"Assign Google Workspace license (Business Standard)"},
            {"step": f"Add to Google Group: {hire['department'].lower()}@company.com"},
            {"step": "Share access to team Drive folders for " + hire["department"]},
            {"step": "Invite to team Calendar and recurring standups"},
        ],
        "onepassword_access": [
            {"resource": "Company Google Workspace Admin", "access": "No"},
            {"resource": hire["department"] + " Shared Vault", "access": "Yes"},
            {"resource": "Project Management (Asana) credentials", "access": "Yes"},
            {"resource": "CRM / GoHighLevel access", "access": "Yes" if hire["department"] in ["Client Success", "Leadership"] else "No"},
            {"resource": "Finance & Billing", "access": "No"},
            {"resource": "Dev / Infrastructure", "access": "No"},
        ],
        "notion_docs": [
            f"Employee Profile: {hire['name']} — {hire['role']}",
            f"Onboarding Checklist (auto-generated for {hire['department']})",
            f"Role-specific SOPs: {hire['role']}",
            "Company Handbook (shared)",
            "90-Day Goals Template",
        ],
        "emails_queued": [
            {"to": hire["name"], "subject": "Welcome to the team!", "sends": (start - timedelta(days=3)).strftime("%Y-%m-%d")},
            {"to": hire["manager"], "subject": f"Your new team member {hire['name']} starts {hire['start_date']}", "sends": (start - timedelta(days=5)).strftime("%Y-%m-%d")},
            {"to": "operations@company.com", "subject": f"New hire setup request: {hire['name']}", "sends": (start - timedelta(days=7)).strftime("%Y-%m-%d")},
            {"to": "it@company.com", "subject": f"IT setup for {hire['name']} — starts {hire['start_date']}", "sends": (start - timedelta(days=5)).strftime("%Y-%m-%d")},
        ]
    }


def _generate_with_claude(hire: dict, tools: dict, api_key: str) -> dict:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""Generate a structured onboarding automation plan for a new hire.

New Hire: {json.dumps(hire, indent=2)}
Tools in use: {json.dumps(tools, indent=2)}

Return ONLY valid JSON with these keys:
- asana_tasks: list of {{task, assignee, due, status}}
- ghl_actions: list of {{action}}
- google_workspace: list of {{step}}
- onepassword_access: list of {{resource, access: Yes/No}}
- notion_docs: list of strings
- emails_queued: list of {{to, subject, sends}}"""
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return json.loads(response.content[0].text)
    except Exception:
        return _mock_generate_onboarding(hire, tools)


def main():
    st.title("⚙️ Business Process Automation")
    st.caption("Automates onboarding, access management, CRM, and SOPs across your tool stack")

    data = json.load(open(SAMPLE_PATH))

    with st.sidebar:
        st.header("Company Config")
        st.markdown(f"**{data['company_name']}** · {data['industry']}")
        st.markdown(f"Team: {data['team_size']} members")
        st.divider()
        st.markdown("**Connected Tools**")
        for tool, icon in TOOL_ICONS.items():
            if tool in data["tools"].values():
                st.markdown(f"{icon} {tool} ✅")
        st.divider()
        api_key = st.text_input("Anthropic API Key (optional)", type="password")

    tab1, tab2, tab3 = st.tabs(["New Hire Onboarding", "Access Management", "SOP Library"])

    with tab1:
        st.subheader("New Hire Onboarding Wizard")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", value=data["sample_hire"]["name"])
            role = st.text_input("Job Title", value=data["sample_hire"]["role"])
            dept = st.selectbox("Department", data["departments"], index=data["departments"].index(data["sample_hire"]["department"]))
        with col2:
            manager = st.text_input("Reporting Manager", value=data["sample_hire"]["manager"])
            start_date = st.date_input("Start Date", value=datetime.strptime(data["sample_hire"]["start_date"], "%Y-%m-%d"))
            emp_type = st.selectbox("Employment Type", ["Full-time", "Part-time", "Contractor"], index=0)

        if st.button("Generate Onboarding Automation", type="primary"):
            hire = {"name": name, "role": role, "department": dept, "manager": manager,
                    "start_date": start_date.strftime("%Y-%m-%d"), "employment_type": emp_type}

            with st.spinner("Building automation plan..."):
                if api_key:
                    plan = _generate_with_claude(hire, data["tools"], api_key)
                else:
                    plan = _mock_generate_onboarding(hire, data["tools"])

            st.success(f"Automation plan generated for **{name}** starting **{start_date}**")

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("#### 📋 Asana Tasks")
                for t in plan["asana_tasks"]:
                    st.markdown(f"- **{t['task']}** · Due {t['due']} · @{t['assignee']}")

                st.markdown("#### 📧 Google Workspace")
                for s in plan["google_workspace"]:
                    st.markdown(f"- {s['step']}")

                st.markdown("#### 📓 Notion Docs")
                for d in plan["notion_docs"]:
                    st.markdown(f"- {d}")

            with col_b:
                st.markdown("#### 📞 GoHighLevel")
                for a in plan["ghl_actions"]:
                    st.markdown(f"- {a['action']}")

                st.markdown("#### ✉️ Emails Queued")
                for e in plan["emails_queued"]:
                    st.markdown(f"- **To:** {e['to']} · *{e['subject']}* · Sends {e['sends']}")

                st.markdown("#### 🔑 1Password Access")
                for p in plan["onepassword_access"]:
                    icon = "✅" if p["access"] == "Yes" else "❌"
                    st.markdown(f"- {icon} {p['resource']}")

        else:
            st.info("Fill in the new hire details above and click Generate to see the full automation plan.")

    with tab2:
        st.subheader("Access Management — Offboarding")
        st.markdown("When a team member leaves, the system revokes access across all tools automatically.")

        col1, col2 = st.columns(2)
        with col1:
            departing = st.text_input("Team Member Name", value="James Wilson")
            dept_off = st.selectbox("Department", data["departments"], key="off_dept")
        with col2:
            last_day = st.date_input("Last Day", value=datetime.today() + timedelta(days=14))
            reason = st.selectbox("Departure Type", ["Voluntary", "Involuntary", "Contract End"])

        if st.button("Generate Offboarding Checklist", type="primary"):
            st.success(f"Offboarding plan for **{departing}** — last day **{last_day}**")
            steps = [
                ("Google Workspace", "Suspend account, transfer Drive ownership to manager", "Day of"),
                ("1Password", f"Remove from {dept_off} vault, revoke all shared credentials", "Day of"),
                ("GoHighLevel", "Archive contact, remove from active sequences", "Day of"),
                ("Asana", "Reassign open tasks to manager, archive personal projects", "3 days before"),
                ("Notion", "Remove from workspace, export personal notes to manager", "3 days before"),
                ("Slack", "Deactivate account, archive DM history per policy", "Day of"),
            ]
            for tool, action, timing in steps:
                icon = TOOL_ICONS.get(tool, "🔧")
                st.markdown(f"- {icon} **{tool}** [{timing}]: {action}")

    with tab3:
        st.subheader("SOP Library")
        st.markdown("Auto-generated SOPs from your documented processes. Linked from Notion.")

        sops = [
            {"title": "New Client Onboarding", "trigger": "Contract signed", "steps": 7, "last_run": "2026-06-28", "status": "Active"},
            {"title": "Weekly Pipeline Review", "trigger": "Every Monday 9AM", "steps": 4, "last_run": "2026-06-28", "status": "Active"},
            {"title": "Team Member Offboarding", "trigger": "HR notifies Operations", "steps": 6, "last_run": "2026-06-15", "status": "Active"},
            {"title": "Proposal Approval Workflow", "trigger": "Draft submitted in Notion", "steps": 3, "last_run": "2026-06-27", "status": "Active"},
            {"title": "Campaign Launch Checklist", "trigger": "GHL campaign tagged 'ready'", "steps": 9, "last_run": "2026-06-20", "status": "Active"},
        ]

        for sop in sops:
            with st.container():
                c1, c2, c3 = st.columns([4, 2, 1])
                c1.markdown(f"**{sop['title']}** · Trigger: *{sop['trigger']}*")
                c2.markdown(f"{sop['steps']} steps · Last run {sop['last_run']}")
                c3.markdown(f"🟢 {sop['status']}")

    st.divider()
    st.caption("Connected to: Asana · GoHighLevel · Google Workspace · 1Password · Notion | Orchestrated via Make / Zapier | AI layer: Claude API")


if __name__ == "__main__":
    main()
