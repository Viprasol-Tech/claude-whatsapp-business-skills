---
name: webhooks
description: Receive WhatsApp Cloud API webhooks safely - the verification handshake (hub.mode, hub.verify_token, hub.challenge), validating X-Hub-Signature-256 as an HMAC-SHA256 of the raw body with the app secret, HTTPS with a valid certificate, the payload shape (entry, changes, value; messages, statuses, contacts, errors), business-scoped user IDs replacing phone numbers, delivery statuses and failures, retries for up to 7 days with duplicates and no ordering guarantee, idempotent processing, capacity planning, and tracking each customer's 24-hour window. Includes a tested signature checker and payload summariser. Use when someone builds or debugs a WhatsApp webhook endpoint, sees signature mismatches, duplicate or out-of-order events, or needs to know if they can reply free-form.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/wa_webhook.py *)
---

# WhatsApp webhooks

Incoming messages and delivery statuses arrive as webhooks. An endpoint that
does not verify signatures accepts forged messages; one that is slow or not
idempotent processes the same message twice. Facts checked 7 December 2026
against Meta's webhook docs; sources in `reference.md`.

## Tool

```bash
python ${CLAUDE_SKILL_DIR}/scripts/wa_webhook.py verify --body raw_body.bin --signature "sha256=..."
python ${CLAUDE_SKILL_DIR}/scripts/wa_webhook.py summarize webhook.json --now 2026-12-07T10:00:00Z
```

`verify` reads the app secret from `WA_APP_SECRET` (set it in your own shell,
not in the chat). `summarize` lists inbound messages, delivery statuses with
error codes, account-level errors, and whether each customer's 24-hour
window is open per business number (group and system messages do not
open a 1:1 window).

## Endpoint

1. **Verification (GET)**: Meta sends `hub.mode=subscribe`,
   `hub.verify_token` and `hub.challenge`. If the token matches yours, answer
   200 with the challenge as the body; otherwise 403.
2. **Events (POST)**: compute `HMAC_SHA256(key=app_secret, msg=raw_body)` and
   compare with `X-Hub-Signature-256` (`sha256=<hex>`) in constant time,
   **before** parsing. Use the raw bytes: parsing and re-serialising the JSON
   changes them. Reject mismatches.
3. Answer **200 quickly** and process in a queue.
4. HTTPS with a certificate from a public CA (self-signed is not supported);
   mutual TLS is optional.

```python
import hashlib, hmac
def valid(raw: bytes, header: str, secret: str) -> bool:
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode(), (header or "").lower().encode())
```

## Payload

`object: "whatsapp_business_account"` -> `entry[].changes[]` with
`field: "messages"` -> `value` containing:

- `messages[]`: inbound messages (`id`, `timestamp`, `type`, content). The
  sender is `from_user_id` (BSUID, always present) and `from` (phone number,
  **may be missing** for users with usernames).
- `statuses[]`: your outbound messages: `sent`, `delivered`, `read`,
  `failed` (with `errors[]`), `played`; recipient as `recipient_id` and/or
  `recipient_user_id`.
- `contacts[]` (profile name, `wa_id` when available, `user_id`), `metadata`
  (your phone number ID), `errors[]`.

Payloads can be up to 3 MB.

## Reliability

- Meta **retries for up to 7 days** on errors and slow answers, and retries
  can produce **duplicates**: deduplicate by message `id` (inbound) and by
  `id` plus `status` (statuses).
- Do not rely on delivery order (retries and parallel delivery can reorder
  events): keep the furthest status reached and ignore going backwards.
- Plan webhook capacity at about 3x your outbound rate plus 1x inbound.
- Store the last inbound timestamp per customer (keyed by BSUID): free-form
  replies are only allowed within 24 hours of it (`messaging-rules-pricing`).
- Media in messages comes as an ID; its download URL expires after 5 minutes
  and the ID after 7 days: fetch it promptly.
