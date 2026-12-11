---
trigger: always_on
---

# Never Commit or Push Secrets

Before any `git commit` or `git push` in any repository, verify that no secrets or sensitive files are staged or tracked:

1. **Check `.gitignore` first:** Confirm `.env`, `.env.local`, `.env.*.local`, private keys (`*.pem`, `*.key`, `*.p12`), and credential files are ignored before staging files.
2. **Scan staged changes before every commit:** Run a pattern check over staged files (for example `git diff --cached`) for API keys, tokens, and secrets (`AIza...`, `sk-...`, `ghp_...`, `github_pat_...`, `xoxb-...`, `AKIA...`, `BEGIN PRIVATE KEY`, or non-placeholder `*_API_KEY=`, `*_SECRET=`, `*_TOKEN=` values).
3. **Use placeholders only in committed examples:** Committed `.env.example` or docs may contain empty values (`GEMINI_API_KEY=`) or obvious placeholders (`your_key_here`), never real credentials.
4. **Stop immediately if a secret is found:** Unstage the file, remove or rotate the secret, and report the finding to the user before pushing.
