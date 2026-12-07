---
name: official-vs-unofficial
description: Decide between the official WhatsApp Business Platform and unofficial automation libraries (whatsapp-web.js, Baileys, WAHA and wrappers built on WhatsApp Web) - what WhatsApp's Terms of Service say about bulk messaging, auto-messaging and unauthorised clients, why business numbers get banned, what the libraries' own disclaimers say, which use cases the Cloud API covers and what it costs, the Business App for small teams, and how to migrate an unofficial bot to the Cloud API. Use when someone wants to automate WhatsApp, asks which library to use, has had a number banned, or plans a WhatsApp bot or MCP server.
---

# Official API or unofficial library?

The most-starred WhatsApp automation projects drive WhatsApp Web like a
browser. They are popular because they are free and need no Meta approval,
and they are the reason many business numbers get banned. Facts checked 7
December 2026; sources in `reference.md`. Not legal advice.

## What the terms say

WhatsApp's Terms of Service forbid using the service for bulk messaging,
auto-messaging or auto-dialling, creating accounts through unauthorised or
automated means, and accessing the service through unauthorised automated
means. whatsapp-web.js, Baileys and WAHA each state that they are not
affiliated with, authorised or endorsed by WhatsApp.

So an unofficial client on a business number can be detected and banned at
any time, losing the number and its chat history with customers, and there
is no support or appeal path for automated use.

## Choosing

| Need | Use |
|---|---|
| Notifications, support, OTPs, campaigns for a business | **Cloud API** (templates, webhooks, `cloud-api-setup`) |
| Marketing at scale | **Marketing Messages API** (Cloud API marketing ends 13 Oct 2027) |
| A few people answering chats by hand | WhatsApp Business App (multi-device) |
| Reading or sending on your own personal account for yourself | unofficial libraries are possible but still against the terms; expect bans and never use them on a number your business depends on |

Never build bulk messaging, scraping of groups or contacts, or "send to
everyone in my phone book" on any library.

## Costs compared honestly

The Cloud API charges per delivered template message (and, since October
2026, for service messages beyond 1,000 free a month per number; see
`messaging-rules-pricing`). Unofficial libraries cost nothing up front and
everything when the number is banned: the number, its history and the
customer trust attached to it.

## Migrating an unofficial bot

1. Register the business number on the Cloud API (it cannot be on the
   Business App and the API at the same time unless you use coexistence
   onboarding, which caps that number at 20 messages per second; check
   current options).
2. Collect opt-in for everyone you will message first (`messaging-rules-pricing`).
3. Turn outbound messages into approved templates (`message-templates`).
4. Replace the Web client's event listener with a webhook endpoint (`webhooks`).
5. Map users by business-scoped user ID, since phone numbers can be hidden.
6. Rate-limit sends to the portfolio's messaging limit (unique users
   messaged outside a service window per moving 24 h) and about 1 message
   per 6 seconds per user.
