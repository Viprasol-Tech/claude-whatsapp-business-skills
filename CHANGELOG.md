# Changelog

All notable changes are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-16

### Fixed
- Skill headers that were not valid YAML, so strict readers could skip the skill; the tests now check this.

## [1.0.0] - 2026-12-07

### Added
- `whatsapp-business` Claude Code plugin with 6 skills: `cloud-api-setup`,
  `messaging-rules-pricing`, `message-templates`, `webhooks`,
  `interactive-flows-media`, `official-vs-unofficial`.
- `wa_template_lint.py`: checks template JSON against Meta's documented limits
  and rejection rules before submission.
- `wa_webhook.py`: X-Hub-Signature-256 verification over the raw body, payload
  summaries with BSUID-aware senders, delivery errors and 24-hour windows.
