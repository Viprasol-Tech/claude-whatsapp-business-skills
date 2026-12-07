#!/usr/bin/env python3
"""Lint a WhatsApp message template before submitting it to Meta for review.

Part of claude-whatsapp-business-skills by Viprasol Tech Private Limited.

  python wa_template_lint.py template.json
  python wa_template_lint.py --self-test

Input: the JSON body you would POST to /<MESSAGING_ACCOUNT_ID>/message_templates
(name, language, category, optional parameter_format, components). ERROR lines
break rules stated in Meta's template docs and will be rejected; WARN lines are
common causes of rejection that Meta does not state as hard rules.
Exit codes: 0 no errors, 1 errors found, 2 input error (unreadable or wrong shape).

Rules checked (Meta template docs, checked 7 December 2026):
  name           lowercase letters, digits and underscores, max 512 characters
  category       MARKETING, UTILITY or AUTHENTICATION
  header text    max 60 characters, at most 1 parameter, example required for it
  body           required, max 1024 characters; cannot start or end with a parameter;
                 an example value for every parameter
  footer         max 60 characters, no parameters
  parameters     positional {{1}}, {{2}}... numbered per component from 1, in order,
                 without gaps; or named {{lower_snake}} with parameter_format named;
                 no special characters inside the braces
  buttons        max 10 in total: quick replies max 10, URL max 2, phone 1, copy code 1;
                 label max 25; URL max 2000, at most 1 variable, at the end, with an
                 example; quick replies grouped together
  authentication no header, no body or footer text (WhatsApp supplies the text);
                 exactly one OTP button (COPY_CODE, ONE_TAP or ZERO_TAP; one-tap and
                 zero-tap need supported_apps with package_name and signature_hash;
                 zero-tap needs zero_tap_terms_accepted); code_expiration_minutes 1-90
"""

from __future__ import annotations

import argparse
import json
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9_]{1,512}$")
VAR_RE = re.compile(r"\{\{(.*?)\}\}")
NAMED_RE = re.compile(r"^[a-z][a-z0-9_]*$")       # Meta's own examples use names like coupon_code_1
CATEGORIES = {"MARKETING", "UTILITY", "AUTHENTICATION"}
BUTTON_LIMITS = {"QUICK_REPLY": 10, "URL": 2, "PHONE_NUMBER": 1, "COPY_CODE": 1}
OTP_TYPES = {"COPY_CODE", "ONE_TAP", "ZERO_TAP"}


class Shape(ValueError):
    """The input is not a template-shaped JSON object."""


def text_of(d: dict, key: str = "text") -> str:
    v = d.get(key)
    if v is None:
        return ""
    if not isinstance(v, str):
        raise Shape(f"{key} must be a string")
    return v


def variables(text: str) -> list[str]:
    return [v.strip() for v in VAR_RE.findall(text or "")]


def check_vars(where: str, text: str, fmt: str, errors: list) -> list[str]:
    vs = variables(text)
    for v in vs:
        if fmt == "named":
            if not NAMED_RE.fullmatch(v):
                errors.append(f"{where}: named parameter {{{{{v}}}}} must be lowercase letters, digits and underscores")
        elif not v.isdigit():
            errors.append(f"{where}: positional parameter {{{{{v}}}}} must be a number "
                          "(or set parameter_format to named)")
    if text.count("{{") != len(vs) or text.count("}}") != len(vs):
        errors.append(f"{where}: unbalanced {{{{ }}}} braces")
    if fmt != "named":
        nums = [int(v) for v in vs if v.isdigit()]
        order = list(dict.fromkeys(nums))            # first appearances
        if order and (sorted(order) != list(range(1, len(order) + 1)) or order != sorted(order)):
            errors.append(f"{where}: parameters {order} must be {{{{1}}}}, {{{{2}}}}, ... from 1, in order, "
                          "without gaps (each component is numbered separately)")
    return vs


def example_count(ex, fmt: str, kind: str) -> int:
    """How many example values a header/body example provides (0 if missing)."""
    if not isinstance(ex, dict):
        return 0
    if fmt == "named":
        items = ex.get(f"{kind}_text_named_params") or []
        return len(items) if isinstance(items, list) else 0
    vals = ex.get(f"{kind}_text") or []
    if isinstance(vals, str):                        # some of Meta's examples give a single string
        return 1
    if kind == "body" and isinstance(vals, list) and vals and isinstance(vals[0], list):
        vals = vals[0]
    return len(vals) if isinstance(vals, list) else 0


def lint(t) -> tuple[list[str], list[str]]:
    if not isinstance(t, dict):
        raise Shape("template must be a JSON object")
    errors, warns = [], []
    name = t.get("name", "")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        errors.append(f"name {name!r}: lowercase letters, digits and underscores only, 1-512 characters")
    cat = str(t.get("category", "")).upper()
    if cat not in CATEGORIES:
        errors.append(f"category {t.get('category')!r}: must be MARKETING, UTILITY or AUTHENTICATION")
    if not t.get("language"):
        errors.append("language is required (for example en_US)")
    fmt = str(t.get("parameter_format") or "positional").lower()
    if fmt not in ("positional", "named"):
        errors.append("parameter_format must be positional or named")
    comps = t.get("components")
    if not isinstance(comps, list) or not comps:
        raise Shape("components must be a non-empty list")
    by_type: dict[str, list] = {}
    for c in comps:
        if not isinstance(c, dict):
            raise Shape("each component must be an object")
        by_type.setdefault(str(c.get("type", "")).upper(), []).append(c)
    for k, v in by_type.items():
        if len(v) > 1:
            errors.append(f"{k}: only one {k.lower()} component allowed")
    header = (by_type.get("HEADER") or [None])[0]
    body = (by_type.get("BODY") or [None])[0]
    footer = (by_type.get("FOOTER") or [None])[0]
    btn_comp = (by_type.get("BUTTONS") or [None])[0]
    buttons = []
    if btn_comp:
        buttons = btn_comp.get("buttons")
        if not isinstance(buttons, list) or not all(isinstance(b, dict) for b in buttons):
            raise Shape("buttons must be a list of objects")

    if cat == "AUTHENTICATION":
        lint_auth(header, body, footer, buttons, errors)
        return errors, warns

    named_seen: list[str] = []
    if header and str(header.get("format", "TEXT")).upper() == "TEXT":
        txt = text_of(header)
        if len(txt) > 60:
            errors.append(f"header: {len(txt)} characters (max 60)")
        hv = check_vars("header", txt, fmt, errors)
        if len(hv) > 1:
            errors.append(f"header: {len(hv)} parameters (max 1)")
        if hv and example_count(header.get("example"), fmt, "header") < len(hv):
            errors.append("header: give an example value for the parameter (example.header_text"
                          + ("_named_params)" if fmt == "named" else ")"))
        named_seen += hv

    btxt = text_of(body) if body else ""
    if not btxt.strip():
        errors.append("body: required")
    else:
        if len(btxt) > 1024:
            errors.append(f"body: {len(btxt)} characters (max 1024)")
        bv = check_vars("body", btxt, fmt, errors)
        stripped = btxt.strip()
        if bv and (stripped.startswith("{{") or stripped.endswith("}}")):
            errors.append("body: cannot start or end with a parameter; add words before/after it")
        distinct = list(dict.fromkeys(bv))
        if distinct and example_count(body.get("example"), fmt, "body") < len(distinct):
            errors.append(f"body: {len(distinct)} parameters need {len(distinct)} example values "
                          + ("(example.body_text_named_params)" if fmt == "named" else "(example.body_text)"))
        if re.search(r"\}\}\s*\{\{", btxt):
            warns.append("body: two parameters next to each other are often rejected; put words between them")
        words = len(re.findall(r"[^\W\d_]+", VAR_RE.sub(" ", btxt)))
        if bv and words < 3 * len(bv):
            warns.append(f"body: {len(bv)} parameters for {words} words of fixed text; Meta rejects templates "
                         "with too many parameters for their length")
        if fmt == "named" and set(named_seen) & set(bv):
            warns.append(f"named parameters reused in header and body: {sorted(set(named_seen) & set(bv))}")

    if footer:
        ftxt = text_of(footer)
        if len(ftxt) > 60:
            errors.append(f"footer: {len(ftxt)} characters (max 60)")
        if variables(ftxt):
            errors.append("footer: parameters are not allowed")

    lint_buttons(buttons, fmt, errors)
    return errors, warns


def lint_buttons(buttons: list, fmt: str, errors: list) -> None:
    if len(buttons) > 10:
        errors.append(f"buttons: {len(buttons)} (max 10)")
    counts: dict[str, int] = {}
    kinds = []
    for i, b in enumerate(buttons, 1):
        kind = str(b.get("type", "")).upper()
        kinds.append(kind)
        counts[kind] = counts.get(kind, 0) + 1
        label = text_of(b)
        if kind not in ("OTP", "COPY_CODE") and len(label) > 25:
            errors.append(f"button {i}: label {len(label)} characters (max 25)")
        if kind == "URL":
            url = text_of(b, "url")
            uv = variables(url)
            if len(url) > 2000:
                errors.append(f"button {i}: URL {len(url)} characters (max 2000)")
            if len(uv) > 1:
                errors.append(f"button {i}: URL has {len(uv)} variables (max 1)")
            if uv and not url.rstrip().endswith("}}"):
                errors.append(f"button {i}: the URL variable must be at the end (it is appended to the URL)")
            if uv and not b.get("example"):
                errors.append(f"button {i}: a URL with a variable needs an example (full URL)")
    for kind, lim in BUTTON_LIMITS.items():
        if counts.get(kind, 0) > lim:
            errors.append(f"buttons: {counts[kind]} {kind} buttons (max {lim})")
    qr = [i for i, k in enumerate(kinds) if k == "QUICK_REPLY"]
    if qr and qr != list(range(qr[0], qr[0] + len(qr))):
        errors.append("buttons: group quick replies together, not mixed with other button types")


def lint_auth(header, body, footer, buttons: list, errors: list) -> None:
    if header:
        errors.append("authentication: no header allowed (no media or text header)")
    if body and text_of(body).strip():
        errors.append("authentication: no body text: WhatsApp supplies '<code> is your verification code.'; "
                      "use add_security_recommendation for the security line")
    if footer:
        if text_of(footer).strip():
            errors.append("authentication: no footer text; use code_expiration_minutes")
        exp = footer.get("code_expiration_minutes")
        if exp is not None and (isinstance(exp, bool) or not isinstance(exp, int) or not 1 <= exp <= 90):
            errors.append(f"authentication: code_expiration_minutes {exp!r} must be a whole number 1-90")
    otp = [b for b in buttons if str(b.get("type", "")).upper() == "OTP"]
    if len(otp) != 1 or len(buttons) != 1:
        errors.append("authentication: exactly one button, of type OTP")
    for b in otp:
        ot = str(b.get("otp_type", "")).upper()
        if ot not in OTP_TYPES:
            errors.append(f"authentication: otp_type {b.get('otp_type')!r} must be COPY_CODE, ONE_TAP or ZERO_TAP")
        if len(text_of(b)) > 25:
            errors.append("authentication: OTP button text max 25 characters")
        if ot in ("ONE_TAP", "ZERO_TAP"):
            apps = b.get("supported_apps")
            ok = isinstance(apps, list) and apps and all(
                isinstance(a, dict) and a.get("package_name") and a.get("signature_hash") for a in apps)
            if not ok and not (b.get("package_name") and b.get("signature_hash")):
                errors.append(f"authentication: {ot} needs supported_apps with package_name and signature_hash")
        if ot == "ZERO_TAP" and b.get("zero_tap_terms_accepted") is not True:
            errors.append("authentication: ZERO_TAP needs zero_tap_terms_accepted: true")


GOOD = {"name": "order_shipped", "language": "en_US", "category": "UTILITY", "components": [
    {"type": "HEADER", "format": "TEXT", "text": "Order {{1}} shipped", "example": {"header_text": ["A-1042"]}},
    {"type": "BODY", "text": "Hi, your order {{1}} left our warehouse and arrives by {{2}}. Track it with the button below.",
     "example": {"body_text": [["A-1042", "12 Dec"]]}},
    {"type": "FOOTER", "text": "Reply STOP to opt out"},
    {"type": "BUTTONS", "buttons": [{"type": "URL", "text": "Track order", "url": "https://example.com/t/{{1}}",
                                     "example": ["https://example.com/t/A-1042"]}]}]}


def _self_test() -> None:
    assert lint(GOOD) == ([], []), lint(GOOD)

    def copy():
        return json.loads(json.dumps(GOOD))

    def body(text, example=None):
        t = copy()
        t["components"][1] = {"type": "BODY", "text": text, **({"example": example} if example else {})}
        return t

    t = copy(); t["name"] = "Order-Shipped"
    assert any("name" in x for x in lint(t)[0])
    ex2 = {"body_text": [["a", "b"]]}
    assert any("start or end" in x for x in lint(body("{{1}} is your order {{2}} ok", ex2))[0])
    assert any("in order" in x for x in lint(body("Hi {{1}}, see {{3}} today please.", ex2))[0])
    assert any("in order" in x for x in lint(body("Hi {{2}}, see {{1}} today please.", ex2))[0])
    assert any("example values" in x for x in lint(body("Hi {{1}}, your order {{2}} is ready today."))[0])
    assert any("1024" in x for x in lint(body("word " * 260))[0])
    assert any("too many parameters" in x for x in lint(body("A {{1}} B {{2}} C {{3}} D.", {"body_text": [["1", "2", "3"]]}))[1])
    assert any("must be a number" in x for x in lint(body("Hello {{#1}} thanks for shopping with us.", {"body_text": [["x"]]}))[0])
    t = copy(); del t["components"][0]["example"]
    assert any("header: give an example" in x for x in lint(t)[0])
    t = copy(); t["components"][3]["buttons"][0]["url"] = "https://e.com/{{1}}/sale"
    assert any("at the end" in x for x in lint(t)[0])
    named = {"name": "pickup", "language": "en_US", "category": "UTILITY", "parameter_format": "named", "components": [
        {"type": "BODY", "text": "Hi {{first_name}}, your order {{order_id}} is ready for pickup today.",
         "example": {"body_text_named_params": [{"param_name": "first_name", "example": "Asha"},
                                                {"param_name": "order_id", "example": "A-1"}]}}]}
    assert lint(named) == ([], []), lint(named)
    named["components"][0]["example"]["body_text_named_params"].pop()
    assert any("example values" in x for x in lint(named)[0])
    btn = copy()
    btn["components"][3]["buttons"] = [{"type": "QUICK_REPLY", "text": "Yes"}, {"type": "URL", "text": "Site", "url": "https://e.com"},
                                       {"type": "QUICK_REPLY", "text": "No"}]
    assert any("group quick replies" in x for x in lint(btn)[0])
    auth = {"name": "login_code", "language": "en_US", "category": "AUTHENTICATION", "components": [
        {"type": "BODY", "add_security_recommendation": True},
        {"type": "FOOTER", "code_expiration_minutes": 10},
        {"type": "BUTTONS", "buttons": [{"type": "OTP", "otp_type": "COPY_CODE", "text": "Copy code"}]}]}
    assert lint(auth) == ([], []), lint(auth)
    for mutate, why in ((lambda a: a["components"][1].update(code_expiration_minutes=True), "1-90"),
                        (lambda a: a["components"].insert(0, {"type": "HEADER", "format": "TEXT", "text": "Hi"}), "no header"),
                        (lambda a: a["components"][2]["buttons"][0].update(otp_type="ONE_TAP"), "supported_apps"),
                        (lambda a: a["components"][2]["buttons"][0].update(otp_type="BOGUS"), "otp_type"),
                        (lambda a: a["components"][2]["buttons"].append({"type": "URL", "text": "x", "url": "https://e.com"}),
                         "exactly one button")):
        a = json.loads(json.dumps(auth))
        mutate(a)
        assert any(why in x for x in lint(a)[0]), (why, lint(a))
    for shape in ([], {"name": "x"}, {**GOOD, "components": [{"type": "HEADER", "text": None}, "x"]},
                  {**GOOD, "components": [{"type": "BUTTONS", "buttons": ["x"]}]}):
        try:
            lint(shape)
        except Shape:
            continue
        raise AssertionError(f"bad shape accepted: {shape!r}")
    print("wa_template_lint self-test passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint a WhatsApp message template JSON before submission")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        _self_test()
        return 0
    if not a.file:
        ap.print_help()
        return 2
    try:
        with open(a.file, encoding="utf-8-sig") as fh:
            errors, warns = lint(json.load(fh))
    except (OSError, ValueError) as exc:          # Shape and JSONDecodeError are ValueErrors
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for e in errors:
        print(f"ERROR {e}")
    for w in warns:
        print(f"WARN  {w}")
    print("OK: no rule violations found" if not errors else f"{len(errors)} error(s): fix before submitting")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
