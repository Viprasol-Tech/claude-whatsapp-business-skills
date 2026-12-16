---
name: message-templates
description: Write WhatsApp message templates that get approved and keep working - categories (marketing, utility, authentication) and automatic re-categorisation, component limits (header 60, body 1024, footer 60, button labels 25), positional {{1}} vs named {{first_name}} parameters, the rejection rules (parameters in order, not at the start or end, not too many for the length, no special characters inside braces), buttons (up to 10 - quick replies, 2 URL, 1 phone, 1 copy code), authentication templates with fixed text and OTP buttons (copy code, one-tap, zero-tap; expiry 1-90 minutes), sending with parameters, pausing and disabling for low quality (132015, 132016), and the 100-per-hour creation limit. Includes a tested template linter. Use when someone creates, debugs or sends WhatsApp templates, gets a rejection, or sees 132000-132016 errors.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/wa_template_lint.py *)
---

# Message templates

Every business-initiated WhatsApp message is a template Meta approved in
advance. Most rejections are mechanical and can be caught before
submitting. Facts checked 7 December 2026 against Meta's template docs;
sources in `reference.md`.

## Tool

```bash
python ${CLAUDE_SKILL_DIR}/scripts/wa_template_lint.py template.json
```

Give it the JSON you would POST to `/<MESSAGING_ACCOUNT_ID>/message_templates`.
ERROR lines break documented rules; WARN lines are common rejection causes
that Meta does not state as hard rules (adjacent parameters, too many
parameters for the text, a URL variable not at the end).

## Rules

| Part | Limit |
|---|---|
| Name | lowercase letters, digits, underscores; up to 512 characters |
| Header (text) | 60 characters, at most 1 parameter |
| Body | 1024 characters; cannot start or end with a parameter |
| Footer | 60 characters, no parameters |
| Buttons | up to 10: quick replies up to 10, URL up to 2, phone number 1, copy code 1; labels 25 characters; quick replies grouped together |
| URL button | up to 2000 characters, one variable (percent-encode its value) |
| Parameters | positional `{{1}}, {{2}}` in order (default) or named `{{first_name}}` with `parameter_format: named`; no `#`, `$`, `%` inside the braces; give example values |
| Volume | up to 100 templates created per hour; review takes up to 24 hours |

## Categories

- **Utility**: tied to a transaction the user started (order, booking,
  account alert). **Marketing**: anything promotional. Since 9 April 2025 a
  template submitted as utility that Meta judges marketing is approved as
  **marketing** (charged and capped as marketing). You can appeal within 60
  days.
- **Authentication**: one-time passcodes only, with WhatsApp's fixed text.

## Authentication templates

- Body text is fixed: "*<code>* is your verification code." Options: a
  security line ("For your security, do not share this code.") with
  `add_security_recommendation`, and an expiry line with
  `code_expiration_minutes` (1-90).
- No URLs, media or emoji; codes up to 15 characters.
- An OTP button is required: **copy code**, **one-tap** autofill or
  **zero-tap** (both Android only, with your app's package and signature hash).
- Set a short `message_send_ttl_seconds` so stale codes are not delivered late.
- Authentication messages go only to the user's primary device.

## Sending with parameters

```json
{"messaging_product": "whatsapp", "to": "919800000001", "type": "template",
 "template": {"name": "order_shipped", "language": {"code": "en_US"},
  "components": [
    {"type": "header", "parameters": [{"type": "text", "text": "A-1042"}]},
    {"type": "body", "parameters": [{"type": "text", "text": "A-1042"}, {"type": "text", "text": "12 Dec"}]},
    {"type": "button", "sub_type": "url", "index": "0", "parameters": [{"type": "text", "text": "A-1042"}]}]}}
```

Named templates send `"parameter_name": "first_name"` with each parameter.

## Errors and health

| Code | Meaning |
|---|---|
| 132000 | wrong number of parameters |
| 132001 | template not found in that language, or not approved |
| 132005 | translated text too long |
| 132007 | template violates policy |
| 132012 | parameter format wrong |
| 132015 | template **paused** for low quality (3 h the first time, 6 h the second) |
| 132016 | template **disabled** (third pause) |

Watch the `message_template_status_update` and quality webhooks, keep a
fallback template for critical notifications, and fix content that users
block or report.
