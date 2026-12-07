# Contributing

Thanks for helping people build on WhatsApp's official platform without getting banned. Fixes, new skills, better
checklists and corrections are all welcome.

## Ways to help

- **Fix a fact.** Meta changes WhatsApp pricing, limits and policy often; link Meta's docs or the policy page for every fact. If a rule, limit
  or header is out of date, open a PR with a link to the official source.
- **Improve a skill.** Each skill is a folder in `plugins/whatsapp-business/skills/`
  with a `SKILL.md` (YAML frontmatter `name` + `description`, then instructions).
- **Add a skill.** Same layout. Keep `SKILL.md` under 500 lines; put long
  reference material in a separate file linked from it.
- **Improve the scripts** in `message-templates/scripts` and `webhooks/scripts`.
  They must stay standard-library only and keep their `--self-test` passing.

## Before you open a PR

```bash
python tests/validate_repo.py
python plugins/whatsapp-business/skills/message-templates/scripts/wa_template_lint.py --self-test
python plugins/whatsapp-business/skills/webhooks/scripts/wa_webhook.py --self-test
```

Code must run as written against a test number (say so if an example was not
run); never include tokens, app secrets, phone numbers or anyone's data.

## Ground rules

- Accuracy over volume: cite official docs for platform facts.
- Terms-of-service notes are general information, not legal advice; cite Meta's developer docs or WhatsApp's policy pages.
- Never include personal data, account ids or keys.
