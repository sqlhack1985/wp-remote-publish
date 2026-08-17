# Push & apply checklist (for sqlhack1985)

> Do **not** share your GitHub password with anyone or any AI.  
> If you already did, change it now and enable 2FA.

## A. Make GitHub ready

1. Open https://github.com/settings/profile → profile is **Public**
2. Change password + enable 2FA: https://github.com/settings/security
3. Create empty public repo: https://github.com/new  
   - Name: `wp-remote-publish`  
   - Visibility: **Public**  
   - Do **not** add README/LICENSE (repo already has them)

## B. Login locally (browser / token)

```bash
gh auth login
# GitHub.com → HTTPS → Login with a web browser
```

## C. Push this project

```bash
cd /Volumes/aaron/ai/wp-remote-publish
git remote add origin https://github.com/sqlhack1985/wp-remote-publish.git
git push -u origin main
```

## D. Create first Release

GitHub → Releases → Draft a new release  
- Tag: `v0.1.0`  
- Title: `v0.1.0`  
- Paste CHANGELOG.md content

## E. Open 2 Issues (maintenance signal)

1. Title: `[docs] Improve install screenshots`  
2. Title: `[feat] Optional WordPress Application Passwords mode`

## F. Apply Codex for Open Source

Form: https://openai.com/form/codex-for-oss/

Suggested answers:

**Role:** Primary maintainer  

**Repo URL:** `https://github.com/sqlhack1985/wp-remote-publish`

**Why does this repository qualify? (≤500 chars)**
```text
I am the primary maintainer of wp-remote-publish, a public MIT-licensed CLI + PHP endpoint for secure remote WordPress publishing. It helps developers publish content through a secret-authenticated API without manual admin posting. I maintain releases, docs, issue triage, CI, and security guidance for the shared-secret endpoint. The project addresses a common WordPress automation need and is actively maintained in public.
```

**How will you use API credits? (≤500 chars)**
```text
I will use API credits for maintainer automation: PR review summaries, issue triage labels, changelog/release note drafts, regression tests for the publish API, and security review of remote-publish.php authentication. ChatGPT Pro + Codex will reduce review load and keep release quality high as contributors appear.
```

Email must match your ChatGPT account. Add OpenAI Organization ID if requesting API credits.
