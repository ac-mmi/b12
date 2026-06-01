# B12 Application Submission

Automated job application submission via GitHub Actions. The workflow runs `submit.py`, which POSTs a **signed**, canonical JSON payload to `https://b12.io/apply/submission`.

The API requires an `X-Signature-256` header: `sha256={hex}` where the hex value is HMAC-SHA256 of the raw UTF-8 request body using the signing secret `hello-there-from-b12`. The JSON body must use sorted keys and compact separators (no extra whitespace).

## Repository structure

```
.
├── .github/
│   └── workflows/
│       └── apply.yml
├── submit.py
├── requirements.txt
└── README.md
```

## Prerequisites

- A [GitHub](https://github.com) account
- [Git](https://git-scm.com/) installed locally
- A publicly accessible resume URL (Google Drive share link, personal site, etc.)

## 1. Create the repository

1. Sign in to GitHub and open **New repository**.
2. Choose a name (for example `b12-application`).
3. Leave the repository **public** or **private** (either works for Actions).
4. Do **not** initialize with a README if you already have local files (avoids merge conflicts).
5. Click **Create repository**.

## 2. Push this code

From the project directory:

```bash
git init
git add .
git commit -m "Add application submission workflow"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPO` with your GitHub username and repository name.

## 3. Configure the resume secret

The resume link is stored as a repository secret (not committed to git).

1. Open your repository on GitHub.
2. Go to **Settings** → **Secrets and variables** → **Actions**.
3. Click **New repository secret**.
4. Name: `RESUME_LINK`
5. Value: your full resume URL (must be reachable by reviewers).
6. Click **Add secret**.

## 4. Run the workflow

1. Open your repository on GitHub.
2. Go to the **Actions** tab.
3. Select **Submit Application** in the left sidebar.
4. Click **Run workflow**, choose the `main` branch, then **Run workflow**.
5. Open the new run and confirm the **Submit application** step succeeds.
6. Copy the **Receipt** line from the job logs and paste it into the Greenhouse application field **Submission receipt/token**.

## 5. Obtain the GitHub Actions run URL

After a workflow run starts:

1. Go to **Actions** and click the run (for example “Submit Application #1”).
2. Copy the URL from the browser address bar.

Format:

```
https://github.com/YOUR_USERNAME/YOUR_REPO/actions/runs/RUN_ID
```

The workflow sets `ACTION_RUN_LINK` automatically using `github.run_id`, so you do not need to paste this URL manually when running from Actions.

For a specific run from the CLI:

```bash
gh run list --workflow=apply.yml
gh run view RUN_ID --web
```

## Environment variables

| Variable | Source |
|----------|--------|
| `APPLICANT_NAME` | Workflow `env` |
| `APPLICANT_EMAIL` | Workflow `env` |
| `RESUME_LINK` | Repository secret |
| `REPOSITORY_LINK` | `github.server_url` + `github.repository` |
| `ACTION_RUN_LINK` | Server URL + repo + `/actions/runs/` + `github.run_id` |
| Timestamp | Generated in UTC inside `submit.py` at run time |
| `SIGNING_SECRET` | Optional; defaults to `hello-there-from-b12` per B12 instructions |

## Local testing

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export APPLICANT_NAME="Aman Chadha"
export APPLICANT_EMAIL="aman.chadha.mmi@gmail.com"
export RESUME_LINK="https://example.com/resume.pdf"
export REPOSITORY_LINK="https://github.com/YOUR_USERNAME/YOUR_REPO"
export ACTION_RUN_LINK="https://github.com/YOUR_USERNAME/YOUR_REPO/actions/runs/1"

python submit.py
```

## Payload sent to the API

```json
{
  "timestamp": "2026-06-01T12:00:00Z",
  "name": "Aman Chadha",
  "email": "aman.chadha.mmi@gmail.com",
  "resume_link": "<from RESUME_LINK secret>",
  "repository_link": "<from GitHub context>",
  "action_run_link": "<from GitHub context>"
}
```
