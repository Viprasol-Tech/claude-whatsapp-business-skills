<div align="center">

<img src=".github/social-preview.png" alt="Claude WhatsApp Business Skills: Claude Code skills for the official WhatsApp Business Platform." width="100%">

# Claude WhatsApp Business API Skills: Templates, Webhooks and Flows

Claude Code skills for the official WhatsApp Business Platform, current to December 2026.

**Cloud API setup · 24-hour window and pricing · templates that get approved · signed webhooks · buttons, lists and Flows · why unofficial libraries get numbers banned**<br>
Service messages are billed since October 2026, marketing moves to a new API by 2027, phone numbers can be hidden. Your integration needs to know.

[![Stars](https://img.shields.io/github/stars/Viprasol-Tech/claude-whatsapp-business-skills?style=for-the-badge&logo=github&color=d9ae58)](https://github.com/Viprasol-Tech/claude-whatsapp-business-skills/stargazers)
[![License: MIT](https://img.shields.io/badge/license-MIT-25342f?style=for-the-badge)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skills_%2B_plugin-d97757?style=for-the-badge)](https://code.claude.com/docs/en/skills)
[![Skills](https://img.shields.io/badge/skills-6-765820?style=for-the-badge)](#-whats-inside)
[![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/claude-whatsapp-business-skills/ci.yml?branch=main&style=for-the-badge&label=tests)](https://github.com/Viprasol-Tech/claude-whatsapp-business-skills/actions/workflows/ci.yml)

[Quick start](#-quick-start) · [What's inside](#-whats-inside) · [Examples](#-just-ask) · [Scripts](#-bundled-scripts) · [Questions](#-questions-people-ask) · [Changelog](CHANGELOG.md)

</div>

---

## 💬 Just ask

Install once, then talk to Claude Code normally. The right skill loads by itself.

```text
> Why was my "diwali offer" template rejected? Fix it.
> My message fails with 131047. What's going on?
> Build a FastAPI webhook for WhatsApp that verifies the signature and dedupes retries.
> How much will 50,000 order updates a month cost after the October 2026 changes?
> Move my whatsapp-web.js bot to the official Cloud API.
> Add a booking form with WhatsApp Flows.
```

## 📦 What's inside

| Skill | What it does |
| --- | --- |
| ⚙️ **`cloud-api-setup`** | Graph v27 sends, system user tokens, verification, the **new account model**, **BSUIDs** (phone numbers can be hidden), **portfolio messaging limits**, throughput, first error codes. |
| 💬 **`messaging-rules-pricing`** | The **24-hour window**, free entry points, **per-message pricing** and the **Oct 2026 service-message charges**, marketing caps, the **Marketing Messages API** deadline, opt-in and banned verticals. |
| 🧾 **`message-templates`** | Limits and **rejection rules**, categories and re-categorisation, named parameters, buttons, **authentication OTP templates**, pausing. Ships a **template linter**. |
| 🔔 **`webhooks`** | Verification handshake, **X-Hub-Signature-256 over the raw body**, payload shape, 7-day retries and duplicates, ordering, windows per customer. Ships a **signature checker**. |
| 🧩 **`interactive-flows-media`** | Buttons, lists, CTA URLs, **Flows endpoint encryption**, media limits and expiry. |
| ⚖️ **`official-vs-unofficial`** | What WhatsApp's terms say about whatsapp-web.js, Baileys and WAHA, why numbers get banned, and how to migrate. |

Facts come from Meta's developer documentation and WhatsApp's policy pages
(checked 7 December 2026) and are linked in every skill's `reference.md`.
Not legal advice.

## ⚡ Quick start

**Option A: Claude Code plugin (recommended)**

```bash
claude plugin marketplace add Viprasol-Tech/claude-whatsapp-business-skills
claude plugin install whatsapp-business@claude-whatsapp-business-skills
```

Skills are then available as `/whatsapp-business:<skill>` and load
automatically when your request matches.

Want every Viprasol plugin? Add the [Viprasol marketplace](https://github.com/Viprasol-Tech/claude-plugins) once:
`claude plugin marketplace add Viprasol-Tech/claude-plugins`, then
`claude plugin install <plugin>@viprasol`.

**Option B: the open `skills` installer** ([skills.sh](https://skills.sh), needs Node.js)

```bash
npx skills add Viprasol-Tech/claude-whatsapp-business-skills --agent claude-code
```

Choose all skills when it asks: some of them share a script.

**Option C: installer** (copies the skills to `~/.claude/skills`, replacing
any existing skills with the same names)

```bash
git clone https://github.com/Viprasol-Tech/claude-whatsapp-business-skills
cd claude-whatsapp-business-skills
bash install.sh                                        # macOS / Linux
powershell -ExecutionPolicy Bypass -File install.ps1   # Windows
```

No Meta account needed to use the skills. The scripts need only Python 3.10+.

## 🧰 Bundled scripts

**`wa_template_lint.py`** - catch rejections before Meta does:

```text
$ python wa_template_lint.py promo.json
ERROR name 'Diwali-Offer': lowercase letters, digits and underscores only, 1-512 characters
ERROR body: cannot start or end with a parameter; add words before/after it
ERROR body: 3 parameters need 3 example values (example.body_text)
ERROR footer: parameters are not allowed
ERROR button 2: the URL variable must be at the end (it is appended to the URL)
ERROR button 2: a URL with a variable needs an example (full URL)
ERROR buttons: group quick replies together, not mixed with other button types
WARN  body: two parameters next to each other are often rejected; put words between them
WARN  body: 3 parameters for 3 words of fixed text; Meta rejects templates with too many parameters for their length
7 error(s): fix before submitting
```

**`wa_webhook.py`** - verify signatures and see who you may still reply to:

```text
$ python wa_webhook.py summarize webhook.json --now 2026-12-05T14:00:00Z
in   2026-12-04 16:00 UTC  from IN.111 (919800000001)  text  wamid.A
in   2026-12-04 13:13 UTC  from IN.222  text  wamid.C
out  2026-12-04 16:01 UTC  to 919800000002  failed  errors: 131047 Re-engagement message
window IN.111: OPEN: free-form replies allowed (closes 2026-12-05 16:00 UTC)
window IN.222: CLOSED: send an approved template (closes 2026-12-05 13:13 UTC)
```

`IN.222` has no phone number in the webhook: since 2026 users can hide it,
so the tool keys customers by their business-scoped user ID.
`wa_webhook.py verify` checks `X-Hub-Signature-256` over the raw body with
`WA_APP_SECRET` from your environment.

## ❓ Questions people ask

### Why does WhatsApp Cloud API return error 131047?

Error 131047 means more than 24 hours have passed since the user last wrote. Free-form messages fail with 131047 outside the 24-hour customer service window. Send an approved template instead. Each new customer message resets the window.
[More on this](plugins/whatsapp-business/skills/messaging-rules-pricing/SKILL.md)

### What do WhatsApp Cloud API errors 130429 and 131056 mean?

As of December 2026, error 130429 means the number hit its throughput limit: 80 messages per second per number by default, up to 1,000 by automatic upgrade. Error 131056 means too many messages went to the same user: about 1 message every 6 seconds, with short bursts allowed.
[More on this](plugins/whatsapp-business/skills/cloud-api-setup/SKILL.md)

### Can I still send marketing messages through WhatsApp Cloud API after 2027?

No. Cloud API stops supporting marketing messages on 13 October 2027, and accounts created on or after 13 April 2027 cannot send marketing through it at all. Build new marketing sends on the Marketing Messages API, which has been generally available since November 2025.
[More on this](plugins/whatsapp-business/skills/messaging-rules-pricing/SKILL.md)

### Is it safe to use whatsapp-web.js or Baileys on a business number?

No. WhatsApp's Terms of Service forbid bulk messaging, auto-messaging and accessing the service through unauthorised automated means. An unofficial client on a business number can be detected and banned at any time, losing the number and its chat history, and there is no support or appeal path for automated use.
[More on this](plugins/whatsapp-business/skills/official-vs-unofficial/SKILL.md)

Answers come from the linked skills, checked in November and December 2026. Rules, fees and limits change, so confirm one before you rely on it.

## 🗂️ Repository layout

```text
.claude-plugin/marketplace.json          marketplace manifest
plugins/whatsapp-business/
  .claude-plugin/plugin.json             plugin manifest
  skills/<skill>/SKILL.md                one folder per skill
  skills/<skill>/reference.md            sources
  skills/message-templates/scripts/wa_template_lint.py
  skills/webhooks/scripts/wa_webhook.py
tests/validate_repo.py                   CI: manifests, frontmatter, links, scripts
```

## ⚠️ Disclaimer

Follow WhatsApp's Business Messaging Policy and Meta's terms: opt-in first, no
prohibited businesses, no unofficial automation on business numbers. Prices
and limits change often: check Meta's pages before budgeting. Viprasol Tech is
not affiliated with Meta or WhatsApp.

## 🤝 Contributing

Corrections that link Meta's developer docs or WhatsApp's policy pages are the
most valuable contribution: pricing and limits changed several times in
2025-2026. See [CONTRIBUTING.md](CONTRIBUTING.md) and run
`python tests/validate_repo.py` before opening a PR. More free Claude Code
packs from Viprasol:
[claude-youtube-analytics-skills](https://github.com/Viprasol-Tech/claude-youtube-analytics-skills) ·
[claude-mt5-skills](https://github.com/Viprasol-Tech/claude-mt5-skills) ·
[claude-trading-risk-skills](https://github.com/Viprasol-Tech/claude-trading-risk-skills) ·
[claude-execution-tca-skills](https://github.com/Viprasol-Tech/claude-execution-tca-skills) ·
[claude-discord-bot-skills](https://github.com/Viprasol-Tech/claude-discord-bot-skills) ·
[claude-freqtrade-skills](https://github.com/Viprasol-Tech/claude-freqtrade-skills) ·
[claude-telegram-bot-skills](https://github.com/Viprasol-Tech/claude-telegram-bot-skills) ·
[claude-voice-agent-skills](https://github.com/Viprasol-Tech/claude-voice-agent-skills) ·
[claude-india-stack-skills](https://github.com/Viprasol-Tech/claude-india-stack-skills) ·
[claude-fintech-skills](https://github.com/Viprasol-Tech/claude-fintech-skills) ·
[claude-trading-skills](https://github.com/Viprasol-Tech/claude-trading-skills) ·
[claude-broker-api-skills](https://github.com/Viprasol-Tech/claude-broker-api-skills) ·
[claude-tradingview-automation-skills](https://github.com/Viprasol-Tech/claude-tradingview-automation-skills) ·
[claude-crypto-bot-skills](https://github.com/Viprasol-Tech/claude-crypto-bot-skills) ·
[claude-ai-trading-agent-skills](https://github.com/Viprasol-Tech/claude-ai-trading-agent-skills) ·
[claude-backtesting-skills](https://github.com/Viprasol-Tech/claude-backtesting-skills) ·
[claude-prediction-market-skills](https://github.com/Viprasol-Tech/claude-prediction-market-skills) ·
[claude-options-trading-skills](https://github.com/Viprasol-Tech/claude-options-trading-skills) ·
[claude-prop-firm-skills](https://github.com/Viprasol-Tech/claude-prop-firm-skills) ·
[claude-market-data-skills](https://github.com/Viprasol-Tech/claude-market-data-skills) ·
[claude-ml-trading-skills](https://github.com/Viprasol-Tech/claude-ml-trading-skills) ·
[claude-video-editing-skills](https://github.com/Viprasol-Tech/claude-video-editing-skills) ·
[claude-audio-editing-skills](https://github.com/Viprasol-Tech/claude-audio-editing-skills).

## 📬 Contact — Viprasol Tech Private Limited

Need a WhatsApp Business integration built on the official API? We build them.

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

## License

[MIT](LICENSE) © 2026 Viprasol Tech Private Limited
