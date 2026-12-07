#!/usr/bin/env python3
"""Verify and read WhatsApp Cloud API webhooks.

Part of claude-whatsapp-business-skills by Viprasol Tech Private Limited.

  python wa_webhook.py verify --body body.json --signature "sha256=..."   # X-Hub-Signature-256 check
  python wa_webhook.py summarize body.json --now 2026-12-07T10:00:00Z      # messages, statuses, 24 h windows
  python wa_webhook.py --self-test

The app secret is read from the WA_APP_SECRET environment variable (never pass
it on the command line). Meta signs the **raw request body bytes**:
X-Hub-Signature-256 = "sha256=" + hex(HMAC_SHA256(key=app_secret, msg=raw_body)).
Verify before parsing; re-serialising the JSON first changes the bytes and the
check fails.

`summarize` lists inbound messages, delivery statuses (with error codes) and,
for each customer who wrote (keyed by the business-scoped user id, BSUID,
when present, since the phone number can be omitted), whether the 24-hour customer service window is
still open at --now (free-form messages allowed) or closed (template only).
Exit codes: verify 0 valid / 1 invalid / 2 input error; summarize 0 / 2.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

WINDOW = timedelta(hours=24)
SIG_RE = re.compile(r"sha256=([0-9a-fA-F]{64})")


def signature(raw: bytes, secret: str) -> str:
    return "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()


def verify(raw: bytes, header: str, secret: str) -> bool:
    m = SIG_RE.fullmatch((header or "").strip())
    if not m or not secret:
        return False
    return hmac.compare_digest(signature(raw, secret).encode(), ("sha256=" + m.group(1).lower()).encode())


def challenge(params: dict[str, str], verify_token: str) -> str | None:
    """GET handshake: return hub.challenge to echo, or None to answer 403."""
    if params.get("hub.mode") == "subscribe" and verify_token and \
            hmac.compare_digest(params.get("hub.verify_token", "").encode(), verify_token.encode()):
        return params.get("hub.challenge")
    return None


def ts(v) -> datetime:
    try:
        return datetime.fromtimestamp(int(v), tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError) as exc:
        raise ValueError(f"bad timestamp {v!r}") from exc


def _list(v) -> list:
    return v if isinstance(v, list) else []


def _errs(items) -> list[str]:
    return [f"{e.get('code')} {e.get('title', '')}".strip() if isinstance(e, dict) else str(e) for e in _list(items)]


def summarize(payload: dict, now: datetime) -> dict:
    """Messages, statuses, errors and 24 h windows keyed by (business phone number id, customer)."""
    if not isinstance(payload, dict) or payload.get("object") != "whatsapp_business_account":
        raise ValueError("not a WhatsApp Business Account webhook (object != whatsapp_business_account)")
    msgs, stats, errors, notes, last_in = [], [], [], [], {}
    for entry in _list(payload.get("entry")):
        if not isinstance(entry, dict):
            notes.append("skipped an entry that is not an object")
            continue
        for ch in _list(entry.get("changes")):
            val = ch.get("value") if isinstance(ch, dict) else None
            if not isinstance(val, dict):
                notes.append("skipped a change without an object value")
                continue
            field = ch.get("field")
            if field not in (None, "messages"):
                notes.append(f"field {field!r} (not messages): not summarised")
                continue
            biz = str((val.get("metadata") or {}).get("phone_number_id", "?")) if isinstance(val.get("metadata"), dict) else "?"
            errors += [f"{biz}: {e}" for e in _errs(val.get("errors"))]
            for m in _list(val.get("messages")):
                if not isinstance(m, dict):
                    notes.append("skipped a message that is not an object")
                    continue
                try:
                    t = ts(m.get("timestamp"))
                except ValueError as exc:
                    notes.append(f"skipped message {m.get('id')}: {exc}")
                    continue
                # since 2026 the phone number (`from`) can be missing; `from_user_id` (BSUID) is always sent
                sender = str(m.get("from_user_id") or m.get("from") or "?")
                msgs.append({"id": m.get("id"), "from": sender, "phone": m.get("from"), "type": m.get("type"),
                             "time": t, "biz": biz, "group": m.get("group_id"), "errors": _errs(m.get("errors"))})
                if m.get("group_id") or m.get("type") in ("system", "unsupported"):
                    continue          # group windows are per group; system messages are not the customer writing
                key = (biz, sender)
                if key not in last_in or t > last_in[key]:
                    last_in[key] = t
            for s in _list(val.get("statuses")):
                if not isinstance(s, dict):
                    notes.append("skipped a status that is not an object")
                    continue
                to = s.get("recipient_user_id") or s.get("recipient_id")
                try:
                    st = ts(s.get("timestamp"))
                except ValueError as exc:
                    notes.append(f"skipped status {s.get('id')}: {exc}")
                    continue
                stats.append({"id": s.get("id"), "to": to, "status": s.get("status"), "time": st,
                              "errors": _errs(s.get("errors")), "biz": biz})
    windows = {k: (t + WINDOW, t + WINDOW > now) for k, t in last_in.items()}
    return {"messages": msgs, "statuses": stats, "windows": windows, "errors": errors, "notes": notes}


SAMPLE = {
    "object": "whatsapp_business_account",
    "entry": [{"id": "WABA_ID", "changes": [{"field": "messages", "value": {
        "messaging_product": "whatsapp",
        "metadata": {"display_phone_number": "15550000000", "phone_number_id": "PHONE_NUMBER_ID"},
        "contacts": [{"profile": {"name": "Asha"}, "wa_id": "919800000001"}],
        "messages": [{"from": "919800000001", "from_user_id": "IN.111", "id": "wamid.A",
                      "timestamp": "1796400000", "type": "text", "text": {"body": "Is my order shipped?"}},
                     {"from_user_id": "IN.222", "id": "wamid.C", "timestamp": "1796390000", "type": "text",
                      "text": {"body": "hi"}}],
        "statuses": [{"id": "wamid.B", "status": "failed", "timestamp": "1796400100",
                      "recipient_id": "919800000002",
                      "errors": [{"code": 131047, "title": "Re-engagement message"}]}],
    }}]}],
}


def _self_test() -> None:
    secret = "test-app-secret"
    raw = json.dumps(SAMPLE, separators=(",", ":")).encode()
    sig = signature(raw, secret)
    assert verify(raw, sig, secret) and verify(raw, sig.upper().replace("SHA256=", "sha256="), secret)
    assert not verify(raw + b" ", sig, secret)                       # any byte change breaks it
    assert not verify(json.dumps(SAMPLE, indent=2).encode(), sig, secret)   # re-serialised JSON
    assert not verify(raw, sig, "other-secret") and not verify(raw, "sha1=abc", secret)
    assert not verify(raw, "", secret) and not verify(raw, sig, "")
    assert challenge({"hub.mode": "subscribe", "hub.verify_token": "tok", "hub.challenge": "123"}, "tok") == "123"
    assert challenge({"hub.mode": "subscribe", "hub.verify_token": "bad", "hub.challenge": "123"}, "tok") is None
    now = ts(1796400000) + timedelta(hours=23)
    s = summarize(SAMPLE, now)
    k1, k2 = ("PHONE_NUMBER_ID", "IN.111"), ("PHONE_NUMBER_ID", "IN.222")
    assert len(s["messages"]) == 2 and s["windows"][k1][1] is True                # keyed by number + BSUID
    assert s["windows"][k2][1] is False                                           # phone-less user, 25.8 h ago
    assert s["statuses"][0]["errors"] == ["131047 Re-engagement message"]
    assert summarize(SAMPLE, ts(1796400000) + timedelta(hours=24, seconds=1))["windows"][k1][1] is False
    # group and system messages do not open a 1:1 window; value-level errors are reported
    odd = json.loads(json.dumps(SAMPLE))
    v = odd["entry"][0]["changes"][0]["value"]
    v["messages"] = [{"from_user_id": "IN.9", "group_id": "G1", "id": "g", "timestamp": "1796400000", "type": "text"},
                     {"from_user_id": "IN.8", "id": "s", "timestamp": "1796400000", "type": "system"},
                     {"from_user_id": "IN.7", "id": "x", "type": "text"}, "junk"]
    v["errors"] = [{"code": 131000, "title": "Something went wrong"}]
    o = summarize(odd, now)
    assert o["windows"] == {} and o["errors"] == ["PHONE_NUMBER_ID: 131000 Something went wrong"], o
    assert len(o["notes"]) == 2 and len(o["messages"]) == 2
    for bad in ({"object": "whatsapp_business_account", "entry": ["x"]},
                {"object": "whatsapp_business_account", "entry": [{"changes": {"a": 1}}]},
                {"object": "whatsapp_business_account", "entry": [{"changes": [{"value": "str"}]}]}):
        summarize(bad, now)                                   # must not crash
    tpl = {"object": "whatsapp_business_account", "entry": [{"changes": [
        {"field": "message_template_status_update", "value": {"event": "APPROVED"}}]}]}
    assert "not summarised" in summarize(tpl, now)["notes"][0]
    try:
        summarize({"object": "page"}, now)
    except ValueError:
        pass
    else:
        raise AssertionError("non-WhatsApp payload accepted")
    print("wa_webhook self-test passed")


def parse_now(s: str | None) -> datetime:
    if not s:
        return datetime.now(timezone.utc)
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify and summarise WhatsApp Cloud API webhooks")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    v = sub.add_parser("verify")
    v.add_argument("--body", required=True, help="file with the raw request body, exactly as received")
    v.add_argument("--signature", required=True, help='the X-Hub-Signature-256 header value, "sha256=..."')
    sm = sub.add_parser("summarize")
    sm.add_argument("body", help="webhook JSON file")
    sm.add_argument("--now", help="ISO time to evaluate 24 h windows at (default: now, UTC)")
    a = ap.parse_args(argv)
    if a.self_test:
        _self_test()
        return 0
    if not a.cmd:
        ap.print_help()
        return 2
    try:
        if a.cmd == "verify":
            secret = os.environ.get("WA_APP_SECRET", "")
            if not secret:
                raise ValueError("set WA_APP_SECRET in the environment")
            with open(a.body, "rb") as fh:
                raw = fh.read()
            ok = verify(raw, a.signature, secret)
            print("VALID signature" if ok else "INVALID signature: reject with 401/403 and do not process")
            return 0 if ok else 1
        with open(a.body, encoding="utf-8-sig") as fh:
            payload = json.load(fh)
        s = summarize(payload, parse_now(a.now))
        for m in s["messages"]:
            who = m["from"] + (f" ({m['phone']})" if m["phone"] and m["phone"] != m["from"] else "")
            extra = f"  group {m['group']}" if m["group"] else ""
            extra += f"  errors: {', '.join(m['errors'])}" if m["errors"] else ""
            print(f"in   {m['time']:%Y-%m-%d %H:%M} UTC  from {who}  {m['type']}  {m['id']}{extra}")
        for st in s["statuses"]:
            err = f"  errors: {', '.join(st['errors'])}" if st["errors"] else ""
            print(f"out  {st['time']:%Y-%m-%d %H:%M} UTC  to {st['to']}  {st['status']}{err}")
        for e in s["errors"]:
            print(f"error {e}")
        multi = len({b for b, _ in s["windows"]}) > 1
        for (biz, user), (closes, open_) in s["windows"].items():
            state = "OPEN: free-form replies allowed" if open_ else "CLOSED: send an approved template"
            label = f"{biz} -> {user}" if multi else user
            print(f"window {label}: {state} (closes {closes:%Y-%m-%d %H:%M} UTC)")
        for n in s["notes"]:
            print(f"note: {n}")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
