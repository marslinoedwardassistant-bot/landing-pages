#!/usr/bin/env python3
"""Refresh data/ratings.json from the public Google Maps listings (no API key).

For each pharmacy: fetch the place page, follow the /maps/preview/place link it
references, and parse the rating + review count out of the preview payload.
On any failure the existing value for that pharmacy is kept, so a bad run
never publishes worse data.
"""
import html as html_lib
import json
import re
import sys
import urllib.request
from datetime import date

UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')

PLACES = {
    "el-raies-pharmacy": (
        "https://www.google.com/maps/place/%D8%B5%D9%8A%D8%AF%D9%84%D9%8A%D8%A9"
        "+%D8%A7%D9%84%D8%B1%D9%8A%D8%B3%E2%80%AD/@30.1121033,31.2941121,15.6z/"
        "data=!4m6!3m5!1s0x1458156f34b1c909:0x9535fa8eb9255a46!8m2!3d30.1139916"
        "!4d31.2920603!16s%2Fg%2F11c1m_z3cb?hl=en"
    ),
    "dr-mohamed-safwat-pharmacy": (
        "https://www.google.com/maps/place/%D8%B5%D9%8A%D8%AF%D9%84%D9%8A%D8%A9"
        "+%D8%A7%D9%84%D8%AF%D9%83%D8%AA%D9%88%D8%B1+%D9%85%D8%AD%D9%85%D8%AF"
        "+%D8%B5%D9%81%D9%88%D8%AA%E2%80%AD/@30.1138235,31.2871762,17z/"
        "data=!3m1!4b1!4m6!3m5!1s0x1458156895e91ea3:0xa6475b57151e9f2e!8m2"
        "!3d30.1138235!4d31.2897458!16s%2Fg%2F11cs3jk12m?hl=en"
    ),
    "shubra-general-hospital": (
        "https://www.google.com/maps/place/%D9%85%D8%B3%D8%AA%D8%B4%D9%81%D9%89"
        "+%D8%B4%D8%A8%D8%B1%D8%A7+%D8%A7%D9%84%D8%B9%D8%A7%D9%85%E2%80%AD/@30.0732611,31.2523541,17z/"
        "data=!3m1!4b1!4m6!3m5!1s0x1458407cdf8935ed:0x86f74539d8928b94!8m2"
        "!3d30.0732611!4d31.2523541!16s%2Fg%2F1tjjfstr?hl=en"
    ),
}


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
    path = "data/ratings.json"
    try:
        data = json.load(open(path))
    except FileNotFoundError:
        data = {}
    changed = False
    for slug, url in PLACES.items():
        try:
            rating, count = get_rating(url)
        except Exception as e:
            print(f"{slug}: FAILED ({e}); keeping existing value", file=sys.stderr)
            continue
        entry = {"rating": rating, "count": count, "updated": str(date.today())}
        if data.get(slug) != entry:
            data[slug] = entry
            changed = True
        print(f"{slug}: {rating} ({count} reviews)")
    if changed:
        with open(path, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("ratings.json updated")
    else:
        print("no changes")


if __name__ == "__main__":
    main()
