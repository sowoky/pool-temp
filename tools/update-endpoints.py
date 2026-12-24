"""Set endpoint_1 / endpoint_2 on the device, then watch /status for the
next POST to each.

    python tools/update-endpoints.py <endpoint_1> [endpoint_2]
    python tools/update-endpoints.py "" <endpoint_2>     # endpoint_2 only
    python tools/update-endpoints.py <endpoint_1> -      # "-" blanks endpoint_2

The admin page's /save treats a missing `au_enabled` field as "unchecked",
so a POST carrying only the endpoints would turn self-update OFF. This
script re-submits every field from the current form and changes only the
endpoints.
"""

import html
import os
import re
import sys
import time

import requests

BASE = "http://pool-temp.local"
AUTH = ("admin", os.environ.get("ADMIN_PASS", "changeme"))


def current_form() -> dict:
    r = requests.get(f"{BASE}/", auth=AUTH, timeout=10)
    r.raise_for_status()
    form = {}
    for tag in re.findall(r"<input\b[^>]*>", r.text):
        name = re.search(r'name="([^"]*)"', tag)
        if not name:
            continue
        if 'type="checkbox"' in tag:
            if " checked" in tag:
                form[name.group(1)] = "1"
            continue
        value = re.search(r'value="([^"]*)"', tag)
        form[name.group(1)] = html.unescape(value.group(1)) if value else ""
    if "endpoint_1" not in form:
        raise SystemExit("admin form has no endpoint_1 field; firmware changed?")
    return form


def counters() -> dict:
    s = requests.get(f"{BASE}/status", timeout=5).json()
    return {k: s[k] for k in ("posts_ep1_ok", "posts_ep1_failed",
                              "posts_ep2_ok", "posts_ep2_failed")}


def main() -> int:
    ep1 = sys.argv[1] if len(sys.argv) > 1 else ""
    ep2 = sys.argv[2] if len(sys.argv) > 2 else ""
    if not ep1 and not ep2:
        print(__doc__)
        return 2

    form = current_form()
    if ep1:
        form["endpoint_1"] = ep1
    if ep2:
        form["endpoint_2"] = "" if ep2 == "-" else ep2
    print(f"endpoint_1 = {form['endpoint_1']!r}")
    print(f"endpoint_2 = {form['endpoint_2']!r}")

    before = counters()
    r = requests.post(f"{BASE}/save", auth=AUTH, data=form, timeout=10,
                      allow_redirects=False)
    print(f"/save -> {r.status_code}")
    if r.status_code not in (200, 303):
        return 1

    print("waiting up to 150s for the next sample cycle ...")
    start = time.time()
    while time.time() - start < 150:
        time.sleep(5)
        now = counters()
        delta = {k: now[k] - before[k] for k in now}
        if any(delta.values()):
            print(f"next cycle: {delta}")
            failed = delta["posts_ep1_failed"] or (form["endpoint_2"] and delta["posts_ep2_failed"])
            return 3 if failed else 0
    print("no POST attempt seen in 150s; check the serial monitor.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
