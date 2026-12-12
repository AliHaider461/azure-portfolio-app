# All site content lives here: edit this file to personalise the portfolio (and for the Task 8 change).
# An empty string for email, linkedin or a project link hides that item on the site.
PROFILE = {
    "name": "Muhammad Ali Haider",
    "role": "AI Automation Developer",
    "tagline": "I build AI agents and automated workflows that take repetitive work off people's plates.",
    "bio": (
        "I design automations that connect tools, sort information and act on it: lead handling, "
        "outreach and content pipelines built with n8n, AI models and agentic systems. "
        "This site is deployed to Azure App Service by a GitHub Actions pipeline."
    ),
    "skill_groups": [
        {"title": "Automation & AI", "items": ["AI automation", "Workflow automation", "Agentic AI", "n8n"]},
        {"title": "Tools", "items": ["Docker basics", "Flutter basics"]},
    ],
    "projects": [
        {
            "name": "Hybrid Factory",
            "status": "Live",
            "problem": "Running many AI coding tasks by hand is slow and hard to keep track of.",
            "built": "An AI build system that routes coding tasks between Claude Code and an agent harness, "
                     "with parallel work lanes, review gates and a run ledger.",
            "tech": ["Agentic AI", "Claude Code", "Python", "GitHub"],
            "link": "https://github.com/AliHaider461/hybrid-factory",
            "featured": True,
        },
        {
            "name": "Inbound Lead Classifier",
            "status": "Live",
            "problem": "Incoming leads arrive mixed together, and the good ones wait too long for a reply.",
            "built": "An n8n workflow that uses AI to sort incoming leads by intent and route each one "
                     "to the right follow-up.",
            "tech": ["n8n", "AI classification", "Webhooks"],
            "link": "",
            "featured": True,
        },
        {
            "name": "Coldly",
            "status": "In development",
            "problem": "Cold outreach done by hand is repetitive and hard to personalise at scale.",
            "built": "A cold outreach system that automates finding, writing to and following up with prospects.",
            "tech": ["Workflow automation", "AI writing"],
            "link": "",
            "featured": False,
        },
        {
            "name": "LinkedIn Autoposter",
            "status": "Live",
            "problem": "Posting on LinkedIn consistently takes time every week.",
            "built": "Drafts LinkedIn posts with AI in my voice and publishes only after I approve them.",
            "tech": ["AI writing", "Automation", "LinkedIn"],
            "link": "",
            "featured": False,
        },
    ],
    "email": "",
    "github": "https://github.com/AliHaider461",
    "linkedin": "",
}
