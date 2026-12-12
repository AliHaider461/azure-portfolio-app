# Flask Portfolio on Azure App Service with GitHub Actions CI/CD

[![Build and deploy](https://github.com/AliHaider461/azure-portfolio-app/actions/workflows/main_deploy.yml/badge.svg)](https://github.com/AliHaider461/azure-portfolio-app/actions/workflows/main_deploy.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask)
![Azure App Service](https://img.shields.io/badge/Azure-App%20Service-0078D4?logo=microsoftazure&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

My personal portfolio site, built with Flask and deployed to **Microsoft Azure App Service** by a **GitHub Actions** pipeline. Every push to `main` is tested and then deployed automatically, with no manual upload step.

**Live site:** _coming soon (`https://<app-name>.azurewebsites.net`)_

<!-- Add screenshots here: docs/screenshots/home.png, docs/screenshots/actions.png -->

## How it works

```mermaid
flowchart LR
    Dev["git push to main"] --> GH["GitHub repository"]
    GH --> Build["Build job<br/>install deps · run pytest"]
    Build -- "tests pass" --> Deploy["Deploy job<br/>azure/login · webapps-deploy"]
    Secret[("AZURE_CREDENTIALS<br/>GitHub secret")] -.-> Deploy
    Deploy --> Azure["Azure App Service<br/>Linux · Python 3.12 · gunicorn"]
    Azure --> Users["Visitors"]
```

1. **Build:** a GitHub-hosted Ubuntu runner installs Python 3.12 and the dependencies, then runs the test suite.
2. **Gate:** if any test fails, the deploy job never starts, so broken code is not released.
3. **Deploy:** a second runner logs in to Azure as a least-privilege service principal and uploads the app.
4. **Run:** App Service installs `requirements.txt` (Oryx build) and starts the app with `gunicorn app:app`.

## Features

- Three pages (Home, Projects, Contact) and a `/health` endpoint for deployment checks
- All content in one file ([`data/profile.py`](data/profile.py)): change the text without touching the HTML
- Accessible by design: WCAG AA contrast, skip link, visible keyboard focus, touch targets of 44px or more, `prefers-reduced-motion` support
- Responsive layout with no JavaScript and no build step
- Automated tests that gate every deployment

## Tech stack

| Layer | Tools |
|---|---|
| App | Python 3.12, Flask 3.1, Jinja2, plain CSS |
| Server | gunicorn on Azure App Service (Linux, Free F1) |
| CI/CD | GitHub Actions: `actions/checkout`, `actions/setup-python`, `azure/login`, `azure/webapps-deploy` |
| Auth | Microsoft Entra service principal scoped to the Web App (*Website Contributor*), stored as a GitHub secret |
| Tests | pytest with the Flask test client |

## Project structure

```
├── app.py                      # Flask routes; gunicorn loads `app`
├── data/profile.py             # all site content
├── templates/                  # Jinja2 pages + shared project card
├── static/css/style.css        # design tokens and layout
├── tests/test_app.py           # pytest suite, run before every deploy
├── .github/workflows/main_deploy.yml
├── requirements.txt
└── docs/LAB_REPORT.md          # full step-by-step lab write-up
```

## Run locally

```bash
python -m venv venv
source venv/bin/activate          # Windows PowerShell: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest
pytest -q
flask --app app run --debug       # http://127.0.0.1:5000
```

## Deploy your own copy

1. Create a Linux **Python 3.12** Web App on Azure App Service.
2. Set the startup command to `gunicorn --bind=0.0.0.0 --timeout 600 app:app` and the app setting `SCM_DO_BUILD_DURING_DEPLOYMENT=true`.
3. Create a service principal scoped to the Web App and save its JSON as the `AZURE_CREDENTIALS` repository secret:
   ```bash
   az ad sp create-for-rbac --name gh-portfolio-deploy --role "Website Contributor" \
     --scopes $(az webapp show -n <app-name> -g <resource-group> --query id -o tsv) --json-auth
   ```
4. Set `AZURE_WEBAPP_NAME` in [`.github/workflows/main_deploy.yml`](.github/workflows/main_deploy.yml) and push to `main`.

Every step, with Azure Portal screenshots and troubleshooting, is in the **[lab report](docs/LAB_REPORT.md)**.

## Security notes

- No credentials are stored in the code. The deploy identity is a GitHub encrypted secret, and it's masked in logs.
- The service principal can manage **this one Web App only**: not the resource group, not the subscription.
- The workflow's GitHub token is read-only (`permissions: contents: read`).
- For production, the same pipeline can switch to OpenID Connect (no stored secret). See the lab report, §4.6.

## Author

**Muhammad Ali Haider**, AI Automation Developer · [GitHub](https://github.com/AliHaider461)

Built as a university lab on cloud CI/CD. It is also the prototype for my full portfolio site.

## License

[MIT](LICENSE)
