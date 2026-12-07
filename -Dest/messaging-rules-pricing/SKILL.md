---
name: messaging-rules-pricing
description: Know what a business may send on WhatsApp, when, and what it costs as of December 2026 - the 24-hour customer service window, templates outside it, the free entry point from click-to-WhatsApp ads (up to 7 days), per-message pricing since July 2025 by category (marketing, utility, authentication, service), the October 2026 change that made service messages and in-window utility messages chargeable beyond 1,000 free service messages a month, volume tiers, per-user marketing caps (error 131049), no marketing delivery to US numbers, the Marketing Messages API replacing Cloud API marketing by October 2027, opt-in rules, prohibited businesses (including lending and debt collection) and AI assistant restrictions. Use when someone plans WhatsApp campaigns or notifications, estimates cost, gets 131047 or 131049, or checks whether their use case is allowed.
---

# Messaging rules and pricing

WhatsApp is strict about who may receive what. Most failed messages and
banned numbers come from ignoring the service window, opt-in or the
business policy. Facts checked 7 December 2026 against Meta's pricing pages
and the WhatsApp Business Messaging Policy (updated 23 September 2026);
sources in `reference.md`. Prices themselves vary by country: read the
current rate card.

## The customer service window

- A message (or call) from the customer opens a **24-hour window**; each new
  customer message resets it.
- Inside it: any message, including free-form text, media and interactive
  messages.
- Outside it: **only approved templates**. Free-form messages fail with
  **131047**.
- **Free entry point**: when a user messages you from a click-to-WhatsApp ad
  (on the Android or iOS app) and you reply within the service window, a free
  entry point window opens from your reply and can last up to 7 days.
  Marketing, utility, authentication and service messages are free inside it;
  Meta Business Agent messages are still charged.

## What you pay (per delivered message)

| Category | Charged | Notes |
|---|---|---|
| Marketing template | yes | per-user frequency caps (131049); not delivered to US (+1) numbers |
| Utility template | yes | in-window utility was free until 30 Sep 2026; charged again since 1 Oct 2026 |
| Authentication template | yes | authentication-international rates in many markets |
| Service (non-template, in window) | **since 1 Oct 2026: 1,000 free per phone number per month, then charged** | without a payment method, service messages beyond the free tier are not delivered |
| Meta Business Agent | yes | new category in 2026 |

- Pricing moved from conversations to **per message** on 1 July 2025.
- Volume tiers (monthly, per portfolio) apply to utility and authentication only.
- Re-check `pricing` before every budget: Meta changed it twice in two years.

## Marketing: plan the move

- The **Marketing Messages API** (`/<PHONE_NUMBER_ID>/marketing_messages`) is
  generally available since November 2025.
- Cloud API stops supporting marketing messages on **13 October 2027**; new
  accounts created on or after 13 April 2027 cannot send marketing through
  Cloud API at all. Build new marketing sends on the Marketing Messages API.
- Users can stop marketing messages; 131050 means they did. Honour it
  everywhere.

## Opt-in and policy

- Contact people only if they gave you their number (or username) **and**
  opted in to messages from you; you choose how to collect opt-in but must be
  able to show it. Respect blocks and opt-outs made on or off WhatsApp.
- Never ask people to send full card numbers, bank account numbers or ID
  numbers in chat.
- Automated chats must offer a prompt, clear way to reach a human.
- **Not allowed regardless of licences**: payday loans, paycheck advances,
  payday and peer-to-peer lending, debt collection, bail bonds, and real, virtual or fake
  currency (including ICOs and binary options); also weapons, drugs, adult
  content, real-money gambling outside listed countries, MLM and more. Check
  the policy for your vertical before building.
- **General-purpose AI assistants**: since 15 January 2026 Meta's terms allow
  them only where legally required; bots that use AI for your own business's
  support are a different case, but read the current terms.

## Avoiding 131049 and low quality

- Send marketing only to people who asked for it, at a sensible frequency.
- Personalise and make every message useful; blocks and reports lower
  quality, which pauses templates and freezes limit growth.
- Prefer utility templates for transactional updates and keep marketing
  content out of them (Meta re-categorises templates automatically).
