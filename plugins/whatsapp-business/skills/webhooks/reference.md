# Sources (checked 7 December 2026)

- Create a webhook endpoint (verification, X-Hub-Signature-256, TLS): https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint
- Webhooks overview (retries up to 7 days, duplicates, 3 MB payloads): https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview
- Business-scoped user IDs in webhooks (from_user_id, recipient_user_id): https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids
- Throughput and webhook capacity planning: https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput
- Media (URL expires after 5 minutes): https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media

The docs say the HMAC is computed over the "JSON payload"; computing it over
the raw request bytes is the standard way to match Meta's signature exactly.
