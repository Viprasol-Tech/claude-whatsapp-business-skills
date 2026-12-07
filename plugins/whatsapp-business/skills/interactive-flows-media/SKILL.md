---
name: interactive-flows-media
description: Build rich WhatsApp conversations with the Cloud API - reply buttons (up to 3, titles 20 characters), list messages (up to 10 rows across up to 10 sections, with title and description limits), call-to-action URL buttons, location requests, WhatsApp Flows (multi-screen forms) and their data endpoint encryption (RSA-OAEP SHA-256 key unwrap, AES-128-GCM, inverted IV for responses, HTTP 421 on decrypt failure, ping health check), and media limits (images 5 MB, video and audio 16 MB, documents 100 MB, stickers) with URL and ID lifetimes. Use when someone designs WhatsApp menus, forms, booking or checkout flows, or sends media.
---

# Interactive messages, Flows and media

Inside a customer service window you can send buttons, lists and forms
instead of asking users to type. Each has hard limits that return an error
when exceeded. Facts checked 7 December 2026 against Meta's docs; sources in
`reference.md`.

## Interactive messages

| Type | Limits |
|---|---|
| Reply buttons | up to **3** buttons; title 20 characters, ID 256; body 1024; footer 60 |
| List | up to **10 rows in total** across up to 10 sections; row title 24, description 72, section title 24, button text 20; body 4096; text header 60 |
| CTA URL | one button, label 20; body 1024; header and footer 60 |
| Location request | body 1024; the user shares a location |

```json
{"messaging_product": "whatsapp", "to": "919800000001", "type": "interactive",
 "interactive": {"type": "button", "body": {"text": "Confirm your booking for Fri 10:00?"},
  "action": {"buttons": [
    {"type": "reply", "reply": {"id": "confirm:8842", "title": "Confirm"}},
    {"type": "reply", "reply": {"id": "reschedule:8842", "title": "Reschedule"}}]}}}
```

The tapped button comes back in a webhook with its `id`: treat it as
untrusted input and check the booking belongs to that user.

## WhatsApp Flows

Flows are multi-screen forms (sign-up, booking, surveys) defined in Flow JSON
and sent as an interactive message. Dynamic flows call your **data
endpoint**:

- Requests carry an AES key encrypted with your RSA public key: unwrap it with
  RSA-OAEP (SHA-256, MGF1 SHA-256) to get a 128-bit key.
- The payload is AES-GCM with the 128-bit tag appended. Encrypt the response
  with the same key and the request IV with **every bit inverted**.
- Return **HTTP 421** when you cannot decrypt (Meta then refreshes keys).
- Answer health checks (`{"action": "ping"}`) with
  `{"data": {"status": "active"}}`.
- Requests are also signed with `X-Hub-Signature-256`: verify it and return
  **HTTP 432** when the signature does not match.
- Keep the private key in a secret store; never log decrypted form data you do
  not need.

## Media

| Type | Max size |
|---|---|
| Image (JPEG, PNG) | 5 MB |
| Video (MP4, 3GP) | 16 MB |
| Audio (AAC, AMR, MP3, M4A, OGG Opus) | 16 MB |
| Document | 100 MB |
| Sticker (WebP) | 500 KB animated, 100 KB static |

- Upload once and reuse the media ID (valid 30 days), or send by public HTTPS
  link.
- Incoming media arrives as an ID (valid 7 days); request its URL and download
  it within **5 minutes**, with your token.
- Scan user uploads before opening them; never forward a user's document to
  other users unchecked.
