# Security policy

## Reporting a vulnerability

Please report security problems privately through
[GitHub security advisories](https://github.com/Viprasol-Tech/claude-whatsapp-business-skills/security/advisories/new)
or by email to [support@viprasol.com](mailto:support@viprasol.com). Do not open a public issue.
We aim to reply within 3 working days.

## Scope

- The bundled scripts (`wa_template_lint.py`, `wa_webhook.py`) read files you
  pass in and make no network calls. `wa_webhook.py` reads the app secret only
  from the WA_APP_SECRET environment variable, never from arguments.
- Skill instructions that could lead an assistant to leak an access token or
  app secret, skip webhook signature checks, or message people without opt-in.

## Keep secrets out of chats

These skills never need your credentials. Never paste a WhatsApp access
token, app secret or customers' phone numbers into an issue, pull request or
chat. If a token or secret has been exposed, rotate it in Meta's App
Dashboard / Business Settings immediately.
