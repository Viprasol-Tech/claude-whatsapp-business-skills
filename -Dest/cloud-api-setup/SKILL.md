---
name: cloud-api-setup
description: Set up and call the official WhatsApp Cloud API correctly as it stands in December 2026 - the On-Premises API is gone (October 2025), Graph API v27 send endpoint, test numbers, system user tokens vs short-lived tokens, business verification and display names, the new account model (Messaging account and WhatsApp account replacing the single WABA from September 2026), business-scoped user IDs (BSUIDs) and usernames that can hide phone numbers, messaging limits shared across the business portfolio (250, 2K, 10K, 100K, unlimited), quality ratings, throughput (80 to 1,000 messages per second), the per-user pair limit, and the error codes you will meet first. Use when someone starts a WhatsApp Business integration, sends their first message, or hits a limit or token error.
---

# WhatsApp Cloud API setup

The Cloud API is Meta-hosted and the only supported way to run a business
number through the API. Facts checked 7 December 2026 against Meta's
developer documentation (now under
`developers.facebook.com/documentation/business-messaging/whatsapp/`);
sources in `reference.md`.

## Send a message

```bash
curl -X POST "https://graph.facebook.com/v27.0/$PHONE_NUMBER_ID/messages" \
  -H "Authorization: Bearer $WA_TOKEN" -H "Content-Type: application/json" \
  -d '{"messaging_product":"whatsapp","to":"919800000001","type":"template",
       "template":{"name":"order_shipped","language":{"code":"en_US"},
         "components":[
           {"type":"header","parameters":[{"type":"text","text":"A-1042"}]},
           {"type":"body","parameters":[{"type":"text","text":"A-1042"},{"type":"text","text":"12 Dec"}]},
           {"type":"button","sub_type":"url","index":"0","parameters":[{"type":"text","text":"A-1042"}]}]}}'
```

Send one entry per variable the template has (header, body, each URL
button); a missing one fails with 132000. The first message to someone is a **template** (see `messaging-rules-pricing`
and `message-templates`); free-form text only works inside a 24-hour window
the customer opened. Keep `WA_TOKEN` in your secret store and shell, never in
code or in a chat with an assistant.

## Setup checklist

| Step | Notes |
|---|---|
| Meta app + WhatsApp product | test account and test number are created for you, with relaxed limits and no payment method |
| Token | a **system user** token for servers (long-lived); the temporary token from the getting-started page expires quickly |
| Business verification | verified portfolios can register up to 20 numbers (2 unverified) and up to 6,000 templates once verified with an approved display name (250 otherwise) |
| Display name | reviewed automatically as you reach higher limits; `name_status` APPROVED or DECLINED |
| Payment method | needed for paid categories; since 1 Oct 2026 also for service messages beyond the free tier |
| Webhook | subscribe to `messages` (`webhooks`) |

**On-Premises API**: the last client version expired on 23 October 2025.
Code that talks to a local WhatsApp container must move to the Cloud API.

## 2026 account changes

- **Accounts split**: from 23 September 2026 the WhatsApp Business Account is
  being split into a *WhatsApp account* (phone numbers) and a *Messaging
  account* (templates, billing, webhooks). Later phases (2027-2028) add a
  `messaging_account_id` on some sends and move endpoints to new IDs: read the
  account-model page before building multi-account tooling.
- **BSUIDs and usernames**: users can hide their phone number behind a
  username. Webhooks always carry a business-scoped user ID (`user_id`,
  `from_user_id`, `recipient_user_id`), and `wa_id` / `from` can be missing.
  Key customers by BSUID, not by phone number. A BSUID is per business
  portfolio and changes when the user changes phone number; failed
  statuses for a message sent to a phone number may carry no
  `recipient_user_id`, so keep your own message-id to customer map.

## Limits

| Limit | Value |
|---|---|
| Messaging limit (unique users messaged outside a service window, moving 24 h) | starts at 250; then 2,000, 10,000, 100,000, unlimited; **shared by all numbers in the business portfolio** since 7 Oct 2025 |
| Raising it | verify the business, or deliver 2,000 high-quality template messages to unique users within 30 days; from 2K up it scales automatically (good quality and at least half the limit used in 7 days) |
| Throughput | 80 messages per second per number by default; up to 1,000 by automatic upgrade (unlimited limit, 100K+ users in 24 h, quality YELLOW or better); over it: error 130429 |
| Same user | about 1 message every 6 seconds (short bursts allowed); over it: 131056 |

Quality (`quality_score` GREEN, YELLOW, RED) is computed from blocks,
reports, mutes and archives over the last 7 days. Low quality stops limit
increases and pauses templates.

## First errors

| Code | Meaning | Do |
|---|---|---|
| 190 | access token expired | use a system user token |
| 131047 | more than 24 h since the user last wrote | send a template |
| 131026 | message undeliverable (not on WhatsApp, old app, terms not accepted) | do not retry blindly |
| 131030 | recipient not in the allowed list (test number) | add the test recipient |
| 130429 | throughput reached | queue and slow down |
| 131056 | too many messages to the same user | space them out |
| 132001 | template missing in that language or not approved | check name and language code |

There is no current official Python or Node SDK (Meta's Node SDK repository is
archived); call the HTTP API directly or use a third-party wrapper you have
reviewed.
