#!/usr/bin/env python3
"""Refresh data/ratings.json (this page only) from its public Google Maps listing (no API key).

Fetch the place page, follow the /maps/preview/place link it
references, and parse the rating + review count out of the preview payload.
On any failure the existing value for that pharmacy is kept, so a bad run
never publishes worse data.
"""
import html as html_lib
import json
import os
import re
import sys
import urllib.request
from datetime import date

UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')

URL = (
    "https://www.google.com/maps/place/%D8%B5%D9%8A%D8%AF%D9%84%D9%8A%D8%A9+%D8%A7%D9%84%D8%B1%D9%8A%D8%B3%E2%80%AD/@30.1121033,31.2941121,15.6z/data=!4m6!3m5!1s0x1458156f34b1c909:0x9535fa8eb9255a46!8m2!3d30.1139916!4d31.2920603!16s%2Fg%2F11c1m_z3cb?hl=en"
)


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Cookie": "CONSENT=YES+cb",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def get_rating(place_url):
    page = fetch(place_url)
    m = re.search(r'href="(/maps/preview/place[^"]+)"', page)
    if not m:
        raise RuntimeError("no preview link on place page")
    preview = fetch("https://www.google.com" + html_lib.unescape(m.group(1)))
    mc = re.search(r'"([\d,]+) reviews?"', preview)
    if not mc:
        raise RuntimeError("review count not found")
    count = int(mc.group(1).replace(",", ""))
    mr = re.search(r",null,null,null,([1-5]\.\d)," + str(count) + r"\]", preview)
    if not mr:
        raise RuntimeError("rating not found next to review count")
    return float(mr.group(1)), count


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "data", "ratings.json")
    try:
        data = json.load(open(path))
    except FileNotFoundError:
        data = {}
    try:
        rating, count = get_rating(URL)
    except Exception as e:
        print(f"FAILED ({e}); keeping existing value", file=sys.stderr)
        return
    entry = {"rating": rating, "count": count, "updated": str(date.today())}
    print(f"{rating} ({count} reviews)")
    if data != entry:
        with open(path, "w") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("ratings.json updated")
    else:
        print("no changes")


if __name__ == "__main__":
    main()
