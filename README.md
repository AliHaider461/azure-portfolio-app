# Flask portfolio on Azure App Service (GitHub Actions CI/CD)

A Flask portfolio site that deploys to Azure App Service automatically on every push to `main`.
The full lab write-up is in [docs/LAB_REPORT.md](docs/LAB_REPORT.md).

## Run locally (Windows PowerShell)
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt pytest
python -m pytest -q
python -m flask --app app run      # http://127.0.0.1:5000
```

## Personalise
Edit `data/profile.py`. All page content comes from there.

## Deploy
1. Create a Linux Python 3.12 Web App and set the startup command `gunicorn --bind=0.0.0.0 --timeout 600 app:app` and the app setting `SCM_DO_BUILD_DURING_DEPLOYMENT=true`.
2. Add the `AZURE_CREDENTIALS` repository secret (see report, Task 4).
3. Set `AZURE_WEBAPP_NAME` in `.github/workflows/main_deploy.yml`, then push to `main`.
