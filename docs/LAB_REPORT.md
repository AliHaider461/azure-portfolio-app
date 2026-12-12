# Automated Deployment of a Web Application on Microsoft Azure App Service Using a GitHub Actions CI/CD Pipeline

**Student:** Muhammad Ali Haider · **Roll no.:** 22 · **Course:** Cloud Computing · **Date:** 12/12/2026

> **Submission status (12/12/2026): all tasks complete**
> - **Live application:** https://aliportfolio22-fdfnfgg0c8endxaw.indiasouthcentral-01.azurewebsites.net
> - **GitHub repository:** https://github.com/AliHaider461/azure-portfolio-app
> - **Azure resources used:** Web App `aliportfolio22` (Linux, Python 3.12, Free F1) in resource group `rg_ali_portfolio`, region India South Central. My own Microsoft account was refused every Azure sign-up option (free account, Azure for Students and pay-as-you-go), so these resources are hosted in a classmate's *Azure for Students* subscription. I did the configuration, deployment and verification myself; the classmate created the service principal (guest users cannot) and sent me its credentials privately.
> - The names in the step-by-step guide below (`rg-portfolio-lab`, `portfolio-yourname`) are examples; the screenshots show the real ones.

This lab builds a Flask portfolio website, stores it in a GitHub repository, and deploys it to Azure App Service automatically every time code is pushed. Every name used below (file names, the `AZURE_CREDENTIALS` secret, the startup command, the workflow file) is the same one used in the project code, so the report and the code match.

---

## 0. Who does what: GitHub, GitHub Actions, runners, Azure, App Service

| Term | What it is | Its job in this lab |
|---|---|---|
| **Git** | Version-control tool on your PC | Records changes (`commit`) and sends them to GitHub (`push`) |
| **GitHub** | Website that hosts Git repositories | Stores the code and the workflow file; holds the `AZURE_CREDENTIALS` secret |
| **GitHub Actions** | GitHub's automation service | Reads `.github/workflows/main_deploy.yml` and starts a run when you push |
| **GitHub runner** | A temporary virtual machine (here `ubuntu-latest`) provided by GitHub | Executes the workflow steps: installs Python, runs tests, logs in to Azure, uploads the app |
| **Microsoft Azure** | Microsoft's cloud platform | Hosts the resource group, the App Service plan and the Web App |
| **Microsoft Entra ID** | Azure's identity service | Holds the service principal the runner uses to log in |
| **Azure App Service** | Azure's managed web hosting (PaaS) | Receives the code, installs `requirements.txt`, and runs it with gunicorn on Linux |

---

## 1. Task 1: Develop the web application

### 1.1 Choice of application
A **personal portfolio website** built with **Flask** (Python). It has a home page (about + skills), a projects page, a contact page, and a `/health` endpoint used for checking the deployment.

### 1.2 Project folder structure
```
azure-portfolio-app/
├── app.py                          # Flask application: routes and the `app` object gunicorn loads
├── requirements.txt                # Python packages Azure installs (Flask, gunicorn)
├── pytest.ini                      # tells pytest to import from the project root
├── data/
│   ├── __init__.py
│   └── profile.py                  # ALL site content (name, bio, skills, projects, links)
├── templates/                      # Jinja2 HTML templates
│   ├── base.html                   # shared layout: header, navigation, footer
│   ├── _project_card.html          # one project card, reused on two pages
│   ├── 404.html                    # friendly page-not-found page
│   ├── index.html                  # home page
│   ├── projects.html               # projects page
│   └── contact.html                # contact page
├── static/
│   └── css/style.css               # styling
├── tests/
│   └── test_app.py                 # automated tests run by the pipeline before deploying
├── .github/
│   └── workflows/
│       ├── main_deploy.yml         # GitHub Actions CI/CD workflow (Task 5)
│       └── ci.yml                  # test-only workflow for dev and pull requests (§8.2)
├── .gitignore                      # keeps venv, caches and secrets out of Git
└── docs/LAB_REPORT.md              # this report
```

### 1.3 Source code

**`app.py`**
```python
from flask import Flask, render_template

from data.profile import PROFILE

# Azure's gunicorn startup command loads this object: gunicorn app:app
app = Flask(__name__)


@app.context_processor
def inject_profile():
    return {"profile": PROFILE}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/projects")
def projects():
    return render_template("projects.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/health")
def health():
    return {"status": "ok"}


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
```
- `app = Flask(__name__)` creates the application. The file is `app.py` and the object is `app`, which is why the startup command is `gunicorn app:app` (module `app`, object `app`).
- `@app.context_processor` makes `profile` available in every template, so content lives in one file (`data/profile.py`).
- Each `@app.route` maps a URL to a function that renders a template.
- `@app.errorhandler(404)` shows a friendly "page not found" page with links back, instead of a bare error.
- `/health` returns JSON `{"status": "ok"}`: a quick way to prove the app is running on Azure.
- `if __name__ == "__main__"` only runs for local testing (`python app.py`); Azure never uses it.

**`requirements.txt`**
```
Flask==3.1.3
gunicorn==27.0.1
```
Azure reads this file during deployment and installs exactly these versions. **gunicorn** is the production web server Azure uses on Linux; Flask's built-in server is only for development.

**`data/profile.py`** (all site content; edit the values to personalise the site)
```python
# All site content lives here: edit this file to personalise the portfolio (and for the Task 8 change).
# An empty string for email, linkedin or a project link hides that item on the site.
PROFILE = {
    "name": "Muhammad Ali Haider",
    "role": "AI Automation Developer",
    "tagline": "I build AI agents and automated workflows, and ship them to the cloud with CI/CD.",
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
```
- Each project has a `status` (*Live* or *In development*), a `problem` and what was `built`, so every card reads problem → solution.
- An empty string for `email`, `linkedin` or a project `link` hides that item instead of showing a broken link.

**`templates/base.html`** (shared layout every page extends: fonts, skip link, navigation, footer)
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{{ profile.name }}, {{ profile.role }}. {{ profile.tagline }}">
  <title>{% block title %}{{ profile.name }} | {{ profile.role }}{% endblock %}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;600;700&display=swap">
  <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <nav class="container nav" aria-label="Main">
      <a class="brand" href="{{ url_for('index') }}">{{ profile.name }}</a>
      <ul>
        <li><a href="{{ url_for('index') }}" {% if request.endpoint == 'index' %}aria-current="page"{% endif %}>Home</a></li>
        <li><a href="{{ url_for('projects') }}" {% if request.endpoint == 'projects' %}aria-current="page"{% endif %}>Projects</a></li>
        <li><a href="{{ url_for('contact') }}" {% if request.endpoint == 'contact' %}aria-current="page"{% endif %}>Contact</a></li>
      </ul>
    </nav>
  </header>
  <main id="main" class="container">
    {% block content %}{% endblock %}
  </main>
  <footer class="container site-footer">
    <p>&copy; {{ profile.name }} · Deployed to Azure App Service with GitHub Actions.</p>
  </footer>
</body>
</html>
```

**`templates/index.html`** (home: hero, about, grouped skills, featured projects)
```html
{% extends "base.html" %}
{% block content %}
<section class="hero">
  <p class="eyebrow">{{ profile.role }}</p>
  <h1>Hi, I'm {{ profile.name }}.</h1>
  <p class="lead">{{ profile.tagline }}</p>
  <div class="actions">
    <a class="button button-primary" href="{{ url_for('projects') }}">See my projects</a>
    <a class="button button-secondary" href="{{ url_for('contact') }}">Contact</a>
  </div>
</section>

<section aria-labelledby="about">
  <h2 id="about">About me</h2>
  <p class="prose">{{ profile.bio }}</p>
</section>

<section aria-labelledby="skills">
  <h2 id="skills">Skills</h2>
  <div class="skill-groups">
    {% for group in profile.skill_groups %}
    <div>
      <h3>{{ group.title }}</h3>
      <ul class="chips">
        {% for skill in group["items"] %}<li>{{ skill }}</li>{% endfor %}
      </ul>
    </div>
    {% endfor %}
  </div>
</section>

<section aria-labelledby="featured">
  <div class="section-head">
    <h2 id="featured">Featured projects</h2>
    <a href="{{ url_for('projects') }}">All projects</a>
  </div>
  <div class="cards">
    {% for project in profile.projects if project.featured %}{% include "_project_card.html" %}{% endfor %}
  </div>
</section>
{% endblock %}
```

**`templates/_project_card.html`** (one project card, reused by the home and projects pages)
```html
<article class="card">
  <div class="card-head">
    <h3>{{ project.name }}</h3>
    <span class="badge {{ 'badge-dev' if project.status == 'In development' else 'badge-live' }}">{{ project.status }}</span>
  </div>
  <dl class="card-body">
    <dt>Problem</dt>
    <dd>{{ project.problem }}</dd>
    <dt>What I built</dt>
    <dd>{{ project.built }}</dd>
  </dl>
  <ul class="chips" aria-label="Technologies">
    {% for t in project.tech %}<li>{{ t }}</li>{% endfor %}
  </ul>
  {% if project.link %}
  <a class="card-link" href="{{ project.link }}" rel="noopener">View on GitHub<span class="visually-hidden"> ({{ project.name }})</span>
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
  </a>
  {% endif %}
</article>
```
`projects.html` loops over every project with the same card; `contact.html` shows email, GitHub and LinkedIn rows with SVG icons, each only if set. Styling (design tokens, layout, focus rings, reduced-motion support) is in `static/css/style.css`. Full files are in the repository.

**`tests/test_app.py`**
```python
import pytest

from app import app
from data.profile import PROFILE


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def page(client, path):
    return client.get(path).get_data(as_text=True)


@pytest.mark.parametrize("path", ["/", "/projects", "/contact", "/health"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_homepage_shows_name(client):
    assert PROFILE["name"] in page(client, "/")


def test_skills_listed(client):
    html = page(client, "/")
    for group in PROFILE["skill_groups"]:
        for skill in group["items"]:
            assert skill in html


def test_projects_have_no_empty_links(client):
    html = page(client, "/projects")
    assert 'href=""' not in html
    for project in PROFILE["projects"]:
        assert project["name"] in html


def test_in_development_badge(client):
    assert "In development" in page(client, "/projects")


def test_contact_has_no_placeholders(client):
    assert "example.com" not in page(client, "/contact")


def test_unknown_page_shows_friendly_404(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert "home page" in response.get_data(as_text=True)


def test_health_reports_ok(client):
    assert client.get("/health").get_json() == {"status": "ok"}
```

### 1.4 Test locally: Visual Studio Code on Windows
Install once: **Python 3.12** from python.org (tick **"Add python.exe to PATH"**), **Git for Windows**, **VS Code** with the **Python** extension (Microsoft).

1. VS Code → **File → Open Folder…** → select `azure-portfolio-app`.
2. **Terminal → New Terminal** (PowerShell opens at the project folder).
3. Run, one at a time:

| Command (PowerShell) | Purpose |
|---|---|
| `py -3.12 -m venv venv` | Create an isolated Python environment in `venv\` |
| `.\venv\Scripts\Activate.ps1` | Activate it (prompt shows `(venv)`) |
| `python -m pip install -r requirements.txt` | Install Flask and gunicorn |
| `python -m pip install pytest` | Install the test tool (only needed locally and in CI) |
| `python -m pytest -q` | Run the tests |
| `python -m flask --app app run` | Start the development server |

If activation fails with *"running scripts is disabled on this system"*, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. VS Code may also ask *"Select interpreter"*: choose the one inside `.\venv`.

> **gunicorn does not run on Windows** (it needs Unix). Locally we use Flask's dev server; on Azure (Linux) gunicorn runs the same `app` object. macOS/Linux users can also try `gunicorn app:app`.

**Expected result:** `pytest` prints `11 passed`. Opening http://127.0.0.1:5000 shows the portfolio home page; `/projects`, `/contact` work; http://127.0.0.1:5000/health shows `{"status":"ok"}`. Stop the server with **Ctrl + C**.

**Screenshot 1a: project structure in VS Code, with `app.py` open**

![Project structure in VS Code](screenshots/1a.png)

**Screenshot 1b: the application running locally**

![Portfolio home page running locally](screenshots/1b.png)

---

## 2. Task 2: Create a GitHub repository

### 2.1 Create the repository on GitHub
1. Sign in at https://github.com → **+** (top right) → **New repository**.
2. **Repository name:** `azure-portfolio-app`. **Visibility:** Public (or Private).
3. **Leave "Add a README", ".gitignore" and "license" unticked**: the repository must be empty, or your first push will be rejected.
4. **Create repository**. Copy the HTTPS URL, e.g. `https://github.com/<your-username>/azure-portfolio-app.git`.

### 2.2 Initialise Git and push (VS Code terminal)

| Command | Purpose |
|---|---|
| `git config --global user.name "Your Name"` | One-time: name recorded in commits |
| `git config --global user.email "you@example.com"` | One-time: email recorded in commits (use your GitHub email) |
| `git init -b main` | Turn the folder into a Git repository with branch `main` |
| `git status` | Show which files Git sees (check `venv\` is **not** listed: `.gitignore` excludes it) |
| `git add .` | Stage all files for the next commit |
| `git commit -m "Initial commit: Flask portfolio app"` | Save a snapshot with a message |
| `git remote add origin https://github.com/<your-username>/azure-portfolio-app.git` | Link the local repo to GitHub under the name `origin` |
| `git remote -v` | Verify the remote URL |
| `git push -u origin main` | Upload commits; `-u` remembers `origin main` for future `git push` |

On the first push Windows opens a **GitHub sign-in window** (Git Credential Manager): choose *Sign in with your browser*.

VS Code alternative: **Source Control** panel (Ctrl+Shift+G) → **Initialize Repository** → type a message → **Commit** → **Publish Branch**.

> If your copy already contains `.github/workflows/main_deploy.yml`, this push starts a workflow run that **fails at "Log in to Azure"** because the secret does not exist yet. That is expected; you will re-run it after Task 4.

**Expected result:** the GitHub repository page lists the structure from §1.2 (and no `venv` folder).

**Screenshot 2: GitHub repository with the source-code structure**

![GitHub repository page](screenshots/2.png)

---

## 3. Task 3: Create Azure App Service (Azure Portal)

Sign in at https://portal.azure.com (Azure for Students works).

### 3.1 Create a resource group
1. Search bar → **Resource groups** → **+ Create**.
2. **Subscription:** your subscription (e.g. *Azure for Students*).
3. **Resource group:** `rg-portfolio-lab`. **Region:** one near you (e.g. *Central India*, *UAE North*, *West Europe*).
4. **Review + create** → **Create**.

A resource group is a folder for related Azure resources; deleting it later deletes everything in it.

### 3.2 Create the Web App
Search bar → **App Services** → **+ Create** → **Web App**. On the **Basics** tab:

| Field | Value | Why |
|---|---|---|
| Subscription | Your subscription | Who pays / owns the resources |
| Resource Group | `rg-portfolio-lab` | Keeps lab resources together |
| Name | e.g. `portfolio-yourname` (globally unique) | Becomes part of the URL and the workflow's `AZURE_WEBAPP_NAME` |
| Secure unique default hostname | Leave as the portal suggests | When on, Azure adds a random suffix to the URL |
| Publish | **Code** | We deploy source code, not a container |
| Runtime stack | **Python 3.12** | Must match `PYTHON_VERSION` in the workflow |
| Operating System | **Linux** | Python on App Service runs on Linux only |
| Region | Same as the resource group | Lower latency, simpler management |
| Linux Plan | **Create new** → `asp-portfolio-lab` | The App Service plan is the VM capacity the app runs on |
| Pricing plan | **Free F1** | Enough for this lab; no cost. (Basic B1+ adds Always On; Standard S1+ adds deployment slots) |

**Deployment** tab: leave **Continuous deployment = Disable**. We write our own workflow in Task 5; enabling it here makes Azure commit a different workflow to your repo.

**Monitoring** tab: Application Insights **No** for now (see §8.5).

**Review + create** → check the summary → **Create** → wait for *"Your deployment is complete"* → **Go to resource**.

### 3.3 Configure the app for Flask
1. **Settings → Environment variables → App settings → + Add**
   Name `SCM_DO_BUILD_DURING_DEPLOYMENT`, Value `true` → **Apply** → **Apply** → **Confirm**.
   This tells Azure's build engine (Oryx) to run `pip install -r requirements.txt` when code arrives.
2. **Settings → Configuration → General settings** (Stack settings) → **Startup Command**:
   ```
   gunicorn --bind=0.0.0.0 --timeout 600 app:app
   ```
   → **Save** → **Continue**. Meaning:
   - `gunicorn`: the production WSGI server installed from `requirements.txt`.
   - `--bind=0.0.0.0`: listen on all network interfaces so App Service can route traffic to the container (App Service forwards port 80/443 to gunicorn's default port 8000).
   - `--timeout 600`: allow slow first starts (Free tier cold start) instead of killing the worker after 30 s.
   - `app:app`: module `app.py`, object `app`.

   (App Service can auto-detect `app.py` and run gunicorn on its own; setting it explicitly makes the behaviour clear and predictable.)

### 3.4 Verify the Web App and its default URL
On the Web App **Overview** page, note **Default domain**, e.g. `portfolio-yourname.azurewebsites.net` (or `portfolio-yourname-<random>.<region>-01.azurewebsites.net` when the unique hostname option was on). Open it.

**Expected result:** an Azure default "Your web app is running and waiting for your content" page. The app exists but has no code yet. Status: **Running**.

**Screenshot 3: Web App overview (Running, Linux, Python 3.12, F1 plan, default domain)**

![Web App overview](screenshots/3.png)

*Private account details (email, subscription ID) are blacked out.*
**Screenshot 4: Configuration, Stack settings with the startup command**

![Startup command configuration](screenshots/4.png)

---

## 4. Task 4: Authentication between GitHub and Azure

### 4.1 Why authentication is needed
The GitHub runner is a machine on the internet that Azure has never seen. Before Azure accepts new code for your Web App it must know **who** is deploying and that they are **allowed** to. We give the runner its own identity, a **service principal** (an app identity in Microsoft Entra ID), with permission on **this one Web App only**, and store its credentials as an encrypted **GitHub secret**.

### 4.2 Retrieve the Web App resource ID
Portal: Web App → **Overview** → **JSON View** (top right) → copy **Resource ID**. Or in **Cloud Shell** (the `>_` icon in the portal top bar → **Bash**):
```bash
az webapp show --name portfolio-yourname --resource-group rg-portfolio-lab --query id --output tsv
```
It looks like `/subscriptions/<sub-id>/resourceGroups/rg-portfolio-lab/providers/Microsoft.Web/sites/portfolio-yourname`.

### 4.3 Create the service principal with minimum permissions
In Cloud Shell (Bash):
```bash
WEBAPP_ID=$(az webapp show --name portfolio-yourname --resource-group rg-portfolio-lab --query id --output tsv)

az ad sp create-for-rbac \
  --name gh-portfolio-deploy \
  --role "Website Contributor" \
  --scopes "$WEBAPP_ID" \
  --json-auth
```
| Part | Meaning |
|---|---|
| `az ad sp create-for-rbac` | Create an Entra app registration + service principal and assign it an Azure role |
| `--name gh-portfolio-deploy` | Display name you will see in Entra ID |
| `--role "Website Contributor"` | Built-in role that can manage and deploy to web apps but **not** change access, billing or other resource types |
| `--scopes "$WEBAPP_ID"` | Role applies to **this Web App only**, not the resource group or subscription (least privilege) |
| `--json-auth` | Prints credentials in the JSON format `azure/login` expects |

Output (values are secret: do not paste them anywhere except the GitHub secret):
```json
{
  "clientId": "xxxxxxxx-...",
  "clientSecret": "xxxxxxxxxxxx",
  "subscriptionId": "xxxxxxxx-...",
  "tenantId": "xxxxxxxx-...",
  "activeDirectoryEndpointUrl": "https://login.microsoftonline.com",
  "resourceManagerEndpointUrl": "https://management.azure.com/",
  ...
}
```
Copy the **whole JSON**, including `{` and `}`. The client secret expires (default 1 year); rerun the command to rotate it.

### 4.4 Add `AZURE_CREDENTIALS` to GitHub
GitHub repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
- **Name:** `AZURE_CREDENTIALS` (exact spelling: the workflow reads `secrets.AZURE_CREDENTIALS`)
- **Secret:** paste the JSON → **Add secret**.

**Expected result:** the secret appears under *Repository secrets*; its value can never be viewed again, only replaced.

**Screenshot 5: AZURE_CREDENTIALS repository secret (value hidden)**

![GitHub repository secret](screenshots/5.png)

### 4.5 Why credentials must never be committed
- Anything pushed to GitHub is copied to every clone and fork and stays in Git history even after you delete the file.
- Public repositories are scanned by bots within minutes; a leaked `clientSecret` lets anyone deploy to, or deface, your Web App.
- GitHub secrets are encrypted, only exposed to workflow runs, and masked as `***` in logs.
- `.gitignore` in this project excludes `.env` and `azure-credentials*.json` as an extra guard.
- If a secret leaks: delete it in **Entra ID → App registrations → gh-portfolio-deploy → Certificates & secrets**, create a new one, update the GitHub secret.

### 4.6 Alternative for production: OpenID Connect (OIDC)
With OIDC there is **no stored password at all**. GitHub issues a short-lived signed token for each workflow run; Entra ID trusts tokens from your repository/branch via a **federated credential** and exchanges it for a short-lived Azure token.

Setup summary: Entra ID → App registrations → your app → **Certificates & secrets → Federated credentials → Add** → scenario *GitHub Actions deploying Azure resources* → organisation, repository, entity *Branch* `main`. Store `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` as secrets (they are identifiers, not passwords). Workflow changes:
```yaml
permissions:
  id-token: write     # allow the job to request an OIDC token
  contents: read

      - uses: azure/login@v3
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
```
Benefits: nothing to leak or rotate, tokens last minutes, trust can be limited to one branch or environment. This lab uses `AZURE_CREDENTIALS` because the assignment requires it.

---

## 5. Task 5: Create the GitHub Actions workflow

### 5.1 Concepts
- **YAML workflow file:** a text file in YAML (indentation-based key/value format) that describes *when* automation runs and *what* it does.
- **`.github/workflows/`:** GitHub Actions only looks for workflow files in this exact folder at the repository root; a file anywhere else is ignored.
- **Trigger (`on:`):** the event that starts a run. `push` to `main` means every commit pushed to `main` starts a run.
- **Job:** a group of steps that runs on one fresh runner. Jobs run in parallel unless linked with `needs:`.
- **Step:** one command (`run:`) or one reusable action (`uses:`), executed in order inside a job.
- **`runs-on`:** which runner image executes the job (`ubuntu-latest` = a GitHub-hosted Ubuntu VM).
- **`actions/checkout`:** downloads your repository onto the runner (the runner starts empty).
- **`actions/setup-python`:** installs the requested Python version on the runner and puts it on PATH.
- **Installing dependencies:** `pip install -r requirements.txt` on the runner so the tests can import Flask.
- **Azure authentication:** `azure/login` reads `AZURE_CREDENTIALS`, signs in as the service principal, and leaves an authenticated Azure CLI session for later steps.
- **`azure/webapps-deploy`:** zips the app folder and uploads it to the Web App's deployment endpoint (Kudu). Because `SCM_DO_BUILD_DURING_DEPLOYMENT=true`, Azure installs `requirements.txt` and restarts the app with the startup command.

### 5.2 Create the file
VS Code: in the Explorer, create folder `.github`, inside it `workflows`, inside it `main_deploy.yml`. **Edit `AZURE_WEBAPP_NAME`** to your Web App name.

**`.github/workflows/main_deploy.yml`**
```yaml
name: Build and deploy Flask app to Azure App Service

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

env:
  AZURE_WEBAPP_NAME: aliportfolio22   # must match the Web App name in the Azure Portal
  PYTHON_VERSION: "3.12"                # must match the App Service runtime stack

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Check out the repository
        uses: actions/checkout@v7

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: pip

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest

      - name: Run tests
        run: pytest -q

      - name: Upload app for the deploy job
        uses: actions/upload-artifact@v7
        with:
          name: python-app
          path: |
            .
            !venv/
            !tests/

  deploy:
    runs-on: ubuntu-latest
    needs: build
    environment:
      name: production
      url: ${{ steps.deploy.outputs.webapp-url }}
    steps:
      - name: Download the app built in the build job
        uses: actions/download-artifact@v8
        with:
          name: python-app

      - name: Log in to Azure
        uses: azure/login@v3
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}

      - name: Deploy to Azure App Service
        id: deploy
        uses: azure/webapps-deploy@v3
        with:
          app-name: ${{ env.AZURE_WEBAPP_NAME }}
          package: .

      - name: Log out of Azure
        if: always()
        run: az logout
```

### 5.3 Line-by-line explanation

| Line(s) | Explanation |
|---|---|
| `name: Build and deploy ...` | Name shown in the GitHub **Actions** tab |
| `on:` | Starts the list of triggers |
| `push: branches: [main]` | Run when commits are pushed to `main` (pushes to other branches are ignored) |
| `workflow_dispatch:` | Adds a **Run workflow** button for manual runs (handy for re-testing) |
| `permissions: contents: read` | The workflow's GitHub token can only read the repo: least privilege |
| `env:` | Variables available to every job |
| `AZURE_WEBAPP_NAME` | Your Web App name; the deploy step targets it |
| `PYTHON_VERSION: "3.12"` | Quoted so YAML does not read it as the number 3.12 (which could become `3.1`); same as Azure runtime |
| `jobs:` | Starts the job list |
| `build:` | First job: install, test, package |
| `runs-on: ubuntu-latest` | Run on a fresh GitHub-hosted Ubuntu VM |
| `steps:` | Ordered list of steps in the job |
| `uses: actions/checkout@v7` | Copy the repository onto the runner; `@v7` pins the major version |
| `uses: actions/setup-python@v7` | Install Python on the runner |
| `python-version: ${{ env.PYTHON_VERSION }}` | `${{ }}` is an expression; reads the env variable defined above |
| `cache: pip` | Reuse downloaded packages between runs (faster builds) |
| `run: \|` | Run shell commands; `\|` allows several lines |
| `pip install -r requirements.txt` | Install the same packages Azure will install |
| `pip install pytest` | Test tool, only needed in CI (not in `requirements.txt`) |
| `run: pytest -q` | Run the tests; a failure stops the workflow, so **broken code is never deployed** |
| `uses: actions/upload-artifact@v7` | Save files from this job so another job can use them |
| `name: python-app` | Artifact name the deploy job downloads |
| `path: . / !venv/ / !tests/` | Package the project folder, excluding `venv` and the tests (Git metadata and other hidden files are excluded automatically) |
| `deploy:` | Second job: ship to Azure |
| `needs: build` | Only start after `build` succeeds; this is the build → deploy stage order |
| `environment: name: production` | Links the job to a GitHub environment (shows deployments in the repo; can require approval, §8.6) |
| `url: ${{ steps.deploy.outputs.webapp-url }}` | Shows the live URL on the run summary |
| `uses: actions/download-artifact@v8` | Fetch the `python-app` artifact into the new runner (each job starts on a clean VM) |
| `uses: azure/login@v3` | Sign in to Azure |
| `creds: ${{ secrets.AZURE_CREDENTIALS }}` | Read the encrypted secret from Task 4; never printed in logs |
| `id: deploy` | Names the step so its outputs (the URL) can be referenced |
| `uses: azure/webapps-deploy@v3` | Upload the package to App Service |
| `app-name: ${{ env.AZURE_WEBAPP_NAME }}` | Which Web App to deploy to |
| `package: .` | Deploy the current folder (the downloaded artifact) |
| `if: always()` + `az logout` | Clear the Azure session even if a previous step failed |

### 5.4 Flask startup command (recap)
Set in **Azure Portal → Web App → Settings → Configuration → General settings → Startup Command**:
`gunicorn --bind=0.0.0.0 --timeout 600 app:app`. It matches this project because the file is `app.py` and the Flask object is `app`. If you rename either, update the command (e.g. `main.py` with `application = Flask(...)` → `main:application`). The command can also be set from the workflow with the `startup-command:` input of `azure/webapps-deploy`, but this lab keeps it in the portal as required.

**Expected result:** the workflow file exists at `.github/workflows/main_deploy.yml` with your Web App name.

**Screenshot 6: the workflow file on GitHub**

![main_deploy.yml on GitHub](screenshots/6.png)

---

## 6. Task 6: Execute the CI/CD pipeline

### 6.1 Commit and push the workflow
```powershell
git add .github/workflows/main_deploy.yml
git commit -m "Add GitHub Actions workflow for Azure deployment"
git push
```

### 6.2 What happens after the push
1. **GitHub receives the commit** on `main`.
2. **GitHub Actions detects the push**: it scans `.github/workflows/` and finds a workflow whose `on: push: branches: [main]` matches.
3. **A run is queued** and GitHub assigns a fresh **runner** (`ubuntu-latest` VM) to the `build` job.
4. **Build stage** (on the runner): checkout → install Python 3.12 → install dependencies → run tests → upload artifact.
5. **Deploy stage** starts only if build succeeded (`needs: build`), on a second fresh runner: download artifact → `azure/login` with the service principal → `azure/webapps-deploy` uploads a zip to App Service.
6. **Inside Azure**, App Service's build engine (Oryx) installs `requirements.txt` into the app's environment, then restarts the container with the startup command `gunicorn ... app:app`.
7. Runners are destroyed after each job; nothing persists on them.

### 6.3 Monitor the run
GitHub repository → **Actions** tab → click the run named after your commit message → you will see the two jobs **build → deploy** connected by an arrow. Click a job to see each step's live log; a green ✓ means success, a red ✗ means failure (expand the step to read the error).

If the run from Task 2 failed because the secret was missing: open it → **Re-run jobs → Re-run all jobs**.

**Expected result:** both jobs green in roughly 1–3 minutes; the deploy job shows the `production` environment URL.

**Screenshot 7: Actions tab with the first successful deployment (run #5, 3m 1s)**

![Successful workflow runs](screenshots/7a.png)

---

## 7. Task 7: Verify the deployment

1. Open the **Default domain** from the Web App Overview (or click the URL on the workflow summary). The first request on the Free tier can take 20–60 s (cold start).
2. Check `/projects`, `/contact` and `/health` (should return `{"status":"ok"}`).

**Expected result:** your portfolio site is live on `https://<name>.azurewebsites.net`.

**Screenshot 8: the live application on Azure (azurewebsites.net URL visible)**

![Live application on Azure](screenshots/8.png)

### 7.1 Check deployment logs
- **GitHub:** Actions → run → *deploy* job → *Deploy to Azure App Service* step.
- **Azure:** Web App → **Deployment Center → Logs** tab: each deployment with commit ID, status and build output (the `pip install` log from Oryx).

### 7.2 Troubleshoot startup errors
- Web App → **Log stream** (under Monitoring): live application/container output, e.g. Python tracebacks, `ModuleNotFoundError`.
- Web App → **Diagnose and solve problems** → *Application Logs* / *Web App Down*.
- Web App → **Monitoring → App Service logs** → turn **Application logging (Filesystem)** On → **Save** for more detail.
- **Advanced Tools (Kudu) → Go → Log stream / Bash**: inspect `/home/LogFiles`, and `/home/site/wwwroot` to confirm files arrived.
- Typical messages: *"Container ... didn't respond to HTTP pings on port 8000"* (gunicorn failed to start: check startup command, imports), *"ModuleNotFoundError: No module named 'flask'"* (`SCM_DO_BUILD_DURING_DEPLOYMENT` missing or `requirements.txt` not deployed).

---

## 8. Task 8: Demonstrate continuous deployment

1. Edit `data/profile.py`, e.g. change `"tagline"` to `"Now deployed automatically with GitHub Actions!"` (or edit `templates/index.html`).
2. Test locally (`python -m pytest -q`, `python -m flask --app app run`).
3. Push:
   ```powershell
   git add .
   git commit -m "Update homepage tagline"
   git push
   ```
4. Open the **Actions** tab: a new run starts automatically within seconds, triggered by the push (nobody clicked anything).
5. When it is green, refresh the Azure URL (hard refresh **Ctrl + F5**).

**Expected result:** the new tagline appears on Azure without any manual upload.

**Screenshot 9: a new run (#7) started automatically by the push of the homepage change**

![Automatically triggered workflow run](screenshots/9.png)
**Screenshot 10: the live site after automatic redeployment, showing the new tagline**

![Updated homepage on Azure](screenshots/10.png)

*Captured directly from https://aliportfolio22-fdfnfgg0c8endxaw.indiasouthcentral-01.azurewebsites.net/ after run #7 finished. The tagline changed from "…that take repetitive work off people's plates" (Screenshot 8) to "…and ship them to the cloud with CI/CD".*

### Continuous vs manual deployment

| | Manual deployment | Continuous deployment (this lab) |
|---|---|---|
| Trigger | A person uploads (zip, FTP, VS Code "Deploy to Web App") | `git push` to `main` |
| Tests | Optional, easy to forget | Always run; failure blocks the deploy |
| Repeatability | Depends on who deploys and their PC | Same steps on a clean runner every time |
| Traceability | Hard to know which code is live | Every deployment linked to a commit in Actions and Deployment Center |
| Credentials | Often on personal machines | Stored once as an encrypted GitHub secret |
| Speed | Minutes of manual work per release | Fully automatic, about 1–3 minutes |

---

## 5 (assignment section). Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| **Workflow not triggering** | File not in `.github/workflows/`; extension not `.yml`/`.yaml`; pushed to a branch other than `main`; Actions disabled | Check path and branch name (`git branch`); Settings → Actions → General → *Allow all actions*; use **Run workflow** (`workflow_dispatch`) to test |
| **YAML syntax / indentation errors** | Tabs instead of spaces; wrong nesting; missing `:` | Use 2 spaces, never tabs; GitHub shows *"Invalid workflow file"* with the line number on the Actions tab; install the VS Code **GitHub Actions** extension for live validation |
| **Authentication failure** (`Login failed`, `AADSTS7000215 invalid client secret`) | Wrong or partial JSON in the secret; secret expired; created without `--json-auth` | Re-run `az ad sp create-for-rbac ... --json-auth` and paste the **whole** JSON again into `AZURE_CREDENTIALS` |
| **Missing GitHub secret** (`Not all values are present. Ensure 'client-id' and 'tenant-id' are supplied`) | Secret not created, misspelt, or created as an *environment* secret with a different environment | Settings → Secrets and variables → Actions: name exactly `AZURE_CREDENTIALS` as a repository secret |
| **Azure permission errors** (`AuthorizationFailed`, `does not have authorization to perform action`) | Role scoped to the wrong resource; `--scopes` ID typo; role assignment not yet propagated | Web App → **Access control (IAM) → Role assignments**: confirm `gh-portfolio-deploy` has *Website Contributor*; wait 5 minutes and re-run. If creating the SP fails with *Insufficient privileges*, your tenant blocks app registrations: ask the lab admin, or use the Web App's **Download publish profile** with `publish-profile:` input as a lab-only fallback |
| **Missing `requirements.txt`** (`ModuleNotFoundError: flask` on Azure; pip error on runner) | File missing, misnamed (`requirement.txt`), or not at repo root | Place `requirements.txt` next to `app.py`, commit, push; confirm it appears on GitHub |
| **Incorrect Python runtime** | Web App created with another stack (e.g. Node) or a different Python version | Configuration → General settings → **Python 3.12**; keep `PYTHON_VERSION` the same in the workflow |
| **Deployment failure** (webapps-deploy step red, `409 Conflict`, `Package deployment failed`) | Wrong `AZURE_WEBAPP_NAME`; Web App stopped; another deployment in progress | Match the name exactly; **Start** the app on Overview; wait and re-run; read Deployment Center → Logs |
| **Flask startup errors** (`didn't respond to HTTP pings on port 8000`) | Wrong startup command, import error, file not named `app.py` | Startup command `gunicorn --bind=0.0.0.0 --timeout 600 app:app`; read **Log stream** for the traceback; run `python -m pytest` locally first |
| **HTTP 500 errors** | Exception in a route; missing template; wrong template folder name | Log stream shows the traceback; folder must be `templates/` (lower case: Linux is case-sensitive); check file names match `render_template()` |
| **App Service configuration problems** (default page still shows; old version served; slow first load) | Deployment did not finish; `SCM_DO_BUILD_DURING_DEPLOYMENT` missing; Free tier sleeps after idle | Check Deployment Center → Logs; add the app setting and redeploy; **Restart** the app; F1 has no Always On, so the first request after idle is slow |

---

## 6 (assignment section). Lab deliverables

| # | Deliverable | Screenshot / document |
|---|---|---|
| 1 | GitHub repository | Repository URL + Screenshot 2 |
| 2 | Source-code structure | Screenshot 1 (VS Code explorer) and Screenshot 2 |
| 3 | Azure App Service configuration | Screenshots 3 and 4 (Overview, startup command); optionally Environment variables showing `SCM_DO_BUILD_DURING_DEPLOYMENT` |
| 4 | GitHub Actions workflow file | Screenshot 6 + the file in the repo |
| 5 | Successful workflow execution | Screenshot 7 |
| 6 | Live application on Azure | Screenshot 8 (URL bar visible) |
| 7 | Updated application after automatic redeployment | Screenshots 9 and 10 |
| 8 | Secret configured (value hidden) | Screenshot 5 |
| 9 | This report | `docs/LAB_REPORT.md` exported to PDF |

Never include the service principal JSON or client secret in a screenshot.

---

## 7 (assignment section). Assessment

### 7.1 Rubric (20 marks)

| Criterion | Marks | Full marks when | Partial | Zero |
|---|---|---|---|---|
| Application development | 3 | App runs locally, multiple pages, templates + static files, tests pass | Runs but single page or no tests | Does not run |
| GitHub repository management | 2 | Clean structure, `.gitignore` excludes `venv`/secrets, meaningful commits | Repo exists but messy or `venv` committed | No repo |
| Azure App Service configuration | 3 | Correct RG, Linux, Python 3.12, plan, startup command, build setting | Created but misconfigured | Not created |
| GitHub Actions workflow | 4 | Correct triggers, build + deploy jobs, tests gate deploy, secret used, current action versions; can explain each line | Works but missing tests or explanations | Missing or invalid |
| Successful deployment | 3 | Live URL serves the app; logs show success | Deployed but errors on some pages | Not reachable |
| Automatic redeployment | 3 | Code change pushed → new run → change visible on Azure, with evidence | Change visible but no evidence of automatic run | Not demonstrated |
| Documentation | 2 | All screenshots, explanations, expected results | Incomplete | None |
| **Total** | **20** | | | |

### 7.2 Viva questions (with model answers)
1. **What is the difference between CI and CD?** CI (continuous integration) builds and tests every change automatically; CD (continuous deployment) also releases every change that passes to the live environment automatically.
2. **Why is the workflow file in `.github/workflows/`?** GitHub Actions only discovers workflows in that folder of the default branch's repository root.
3. **What is a GitHub runner and who provides it here?** A VM that executes jobs; GitHub provides a fresh `ubuntu-latest` VM per job and deletes it afterwards.
4. **Why do we use gunicorn instead of `flask run` on Azure?** Flask's built-in server is single-process and meant for development; gunicorn is a production WSGI server that handles concurrent requests and is what App Service runs on Linux.
5. **What does `app:app` in the startup command mean?** Module `app` (file `app.py`) and the Flask object named `app` inside it.
6. **What is a service principal and why "Website Contributor" scoped to the Web App?** An identity for an application in Entra ID; that role at that scope lets it deploy to this one app and nothing else (least privilege).
7. **Why not put the credentials in the YAML file?** The repo and its history are shared and copied; secrets would be exposed permanently. GitHub secrets are encrypted and masked in logs.
8. **How does OIDC improve on `AZURE_CREDENTIALS`?** No long-lived secret is stored; GitHub gets a short-lived token per run that Entra ID trusts through a federated credential.
9. **What does `needs: build` do, and why does it matter?** It makes deploy wait for build to succeed, so failing tests stop broken code from being deployed.
10. **What does `SCM_DO_BUILD_DURING_DEPLOYMENT=true` do?** Tells App Service's Oryx build engine to install `requirements.txt` on the server during deployment, so Flask and gunicorn are available at startup.

---

## 8 (assignment section). Advanced challenges (optional)

### 8.1 Automated testing before deployment: done
The `build` job runs `pytest -q`, and `deploy` has `needs: build`. To see it work: break a test, push, and observe the deploy job is **skipped**.

### 8.2 Development and production branches: implemented
The repository has a second workflow, `.github/workflows/ci.yml`, that **only tests** (never deploys). It runs on pushes to `dev` and on every pull request into `main`:
```yaml
on:
  push:
    branches: [dev]
  pull_request:
    branches: [main]
```
Workflow: work on `dev` (`git checkout -b dev`, `git push -u origin dev`), open a **Pull Request** `dev → main`, and the PR page shows the *Test* check running. Merge only when it is green; the merge is a push to `main`, which runs `main_deploy.yml` and deploys.

**Screenshot A1: pull request merged after the Test check passed**

![Pull request with passing check](screenshots/A1.png)

To enforce it: Settings → **Rules → Rulesets → New branch ruleset** → target `main` → *Require a pull request before merging* and *Require status checks to pass* (select `test`). Enable this **after** Task 8, because Task 8 pushes straight to `main`.

### 8.3 Separate staging and production environments
Create a second Web App (e.g. `portfolio-yourname-staging`) and a second service principal scoped to it, stored as `AZURE_CREDENTIALS_STAGING`. Deploy `dev` to staging and `main` to production:
```yaml
  deploy-staging:
    if: github.ref == 'refs/heads/dev'
    needs: build
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/download-artifact@v8
        with: { name: python-app }
      - uses: azure/login@v3
        with: { creds: "${{ secrets.AZURE_CREDENTIALS_STAGING }}" }
      - uses: azure/webapps-deploy@v3
        with: { app-name: portfolio-yourname-staging, package: . }
```
(Add `if: github.ref == 'refs/heads/main'` to the production `deploy` job and `dev` to the `push` branches.)

### 8.4 Azure App Service deployment slots
Requires **Standard S1 or higher** (not available on Free F1; scale up via **Scale up (App Service plan)** to try it). Web App → **Deployment slots → Add slot** → `staging`. Deploy with `slot-name: staging` in `azure/webapps-deploy`, test `https://<name>-staging.azurewebsites.net`, then **Swap** staging ↔ production for a zero-downtime release (and instant rollback by swapping back).

### 8.5 Application Insights monitoring
Web App → **Monitoring → Application Insights → Turn on Application Insights** → create new resource → **Apply**. For Python on Linux this enables auto-instrumentation (requests, failures, response times). View in the Application Insights resource: **Live metrics**, **Failures**, **Performance**. Generate traffic by browsing the site.

### 8.6 Deployment approval and production release
GitHub repository → **Settings → Environments → production** (created automatically by the first run) → **Required reviewers** → add yourself → **Save protection rules**. Now each run pauses before `deploy` with *"Waiting for review"*; click **Review deployments → Approve and deploy** to release. Optionally restrict **Deployment branches** to `main`. (Required reviewers on private repositories need a paid GitHub plan; public repositories are free.)

---

## 9 (assignment section). Diagrams

### 9.1 Overall CI/CD architecture
```mermaid
flowchart LR
    Dev["Developer<br/>VS Code on Windows"] -- "git push" --> Repo["GitHub repository<br/>code + main_deploy.yml"]
    Repo -- "push event" --> GHA["GitHub Actions<br/>workflow engine"]
    GHA -- "assigns jobs" --> Runner["GitHub-hosted runner<br/>ubuntu-latest"]
    Secret[("GitHub secret<br/>AZURE_CREDENTIALS")] -. "injected at run time" .-> Runner
    Runner -- "azure/login" --> Entra["Microsoft Entra ID<br/>service principal"]
    Runner -- "azure/webapps-deploy (zip)" --> AppSvc["Azure App Service<br/>Linux · Python 3.12 · F1"]
    AppSvc -- "HTTPS *.azurewebsites.net" --> User["Visitors"]
```

### 9.2 GitHub Actions workflow execution
```mermaid
flowchart TD
    T["Trigger: push to main<br/>or Run workflow"] --> B1
    subgraph build["Job: build (runner 1)"]
        B1["actions/checkout"] --> B2["actions/setup-python 3.12"] --> B3["pip install -r requirements.txt"] --> B4{"pytest passes?"}
        B4 -- yes --> B5["upload-artifact: python-app"]
    end
    B4 -- no --> F["Run fails<br/>deploy skipped"]
    B5 --> D1
    subgraph deploy["Job: deploy (runner 2) · needs: build"]
        D1["download-artifact"] --> D2["azure/login with AZURE_CREDENTIALS"] --> D3["azure/webapps-deploy"] --> D4["az logout"]
    end
    D3 --> OK["Live on Azure"]
```

### 9.3 Build versus deployment stages
```mermaid
flowchart LR
    subgraph BUILD["BUILD stage: GitHub runner"]
        direction TB
        a["Get code"] --> b["Install Python + deps"] --> c["Run tests"] --> d["Package artifact"]
    end
    subgraph DEPLOY["DEPLOY stage"]
        direction TB
        e["Runner: authenticate to Azure"] --> f["Runner: upload zip to App Service"] --> g["Azure (Oryx): pip install requirements.txt"] --> h["Azure: start gunicorn app:app"]
    end
    BUILD -- "artifact passes only if tests pass" --> DEPLOY
```

### 9.4 GitHub runner interaction with Azure
```mermaid
sequenceDiagram
    participant R as GitHub runner
    participant E as Microsoft Entra ID
    participant ARM as Azure Resource Manager
    participant K as App Service (Kudu deploy endpoint)
    participant W as Web App container
    R->>E: azure/login: clientId + clientSecret (from AZURE_CREDENTIALS)
    E-->>R: access token (service principal)
    R->>ARM: webapps-deploy: look up Web App (Website Contributor role checked)
    ARM-->>R: Web App details and deploy endpoint
    R->>K: upload zip package (token-authenticated)
    K->>K: Oryx build: pip install -r requirements.txt
    K->>W: restart with gunicorn --bind=0.0.0.0 app:app
    W-->>K: responds to health ping on port 8000
    K-->>R: deployment succeeded
    R->>R: az logout
```

### 9.5 Continuous deployment after a code update
```mermaid
sequenceDiagram
    actor S as Student
    participant G as GitHub repo
    participant A as GitHub Actions
    participant Z as Azure App Service
    S->>S: edit data/profile.py (new tagline)
    S->>G: git commit + git push
    G->>A: push event on main
    A->>A: build job: install, test, package
    A->>Z: deploy job: login + webapps-deploy
    Z->>Z: install deps, restart app
    S->>Z: refresh https://<name>.azurewebsites.net
    Z-->>S: updated homepage
```

---

## 10. Conclusion
The Flask portfolio was developed and tested locally in VS Code, versioned with Git and pushed to GitHub, and hosted on Azure App Service (Linux, Python 3.12). A least-privilege service principal stored as the `AZURE_CREDENTIALS` secret let a two-job GitHub Actions workflow test and deploy the app on every push to `main`. The final demonstration showed a homepage change going live with no manual step, which is the core benefit of CI/CD: fast, repeatable, tested releases traced to a commit.

## References
- Microsoft Learn: Deploy to App Service using GitHub Actions: https://learn.microsoft.com/azure/app-service/deploy-github-actions
- Microsoft Learn: Configure a Linux Python app for Azure App Service: https://learn.microsoft.com/azure/app-service/configure-language-python
- Microsoft Learn: Use GitHub Actions to connect to Azure: https://learn.microsoft.com/azure/developer/github/connect-from-azure
- GitHub Docs: Workflow syntax for GitHub Actions: https://docs.github.com/actions/writing-workflows/workflow-syntax-for-github-actions
- Action repositories: actions/checkout, actions/setup-python, actions/upload-artifact, actions/download-artifact, azure/login, azure/webapps-deploy
