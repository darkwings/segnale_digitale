#!/usr/bin/env python3
"""Finds and downloads photos with a free licence from Wikimedia Commons.

  python3 commons.py search "Jensen Huang"                 # candidates, OK = free licence
  python3 commons.py get "File:Name.jpg" cover.jpg [1600]  # downloads it and prints the credit

Works without an account. For higher limits, put a Wikimedia token in the WIKIMEDIA_TOKEN variable.
Wikimedia asks automated clients to say who they are: put your page's address in KIT_CONTACT.
When Commons does not answer, the search moves to Pexels (pexels.py) and prints "PX pexels:ID" lines.
"""
import html, json, os, sys, time, re, urllib.error, urllib.parse, urllib.request

UA = f"FacelessPageKit/1.0 ({os.environ.get('KIT_CONTACT', 'personal use')})"
API = "https://commons.wikimedia.org/w/api.php"
TOKEN = os.environ.get("WIKIMEDIA_TOKEN")
AUTH = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}
OK = re.compile(r"^(CC BY(-SA)? \d|CC0|Public domain|PD)", re.I)   # never -NC or -ND: the page may earn, and slides change the photo


def call(params, tries=8, budget=60):
    """Commons can answer "too many requests" for a while: try for about a minute, then give up."""
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    why = ""
    t0 = time.time()
    for i in range(tries):
        wait = min(2 + 2 * i, 15)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, **AUTH}), timeout=30) as r:
                j = json.loads(r.read().decode())
            if "error" not in j:  # an API error (lag, rate limit) is not an empty result
                return j
            why = j["error"].get("code", "API error")
            if "oauth" in why:  # wrong or revoked token: retrying does not help
                why += ": the Wikimedia token is not valid"
                break
        except urllib.error.HTTPError as e:
            why = f"HTTP {e.code}"
            ra = e.headers.get("Retry-After", "")
            if ra.isdigit():
                wait = max(wait, min(int(ra), 60))
        except Exception as e:
            why = str(e)
        if i == tries - 1 or time.time() - t0 + wait > budget:
            break
        time.sleep(wait)
    raise SystemExit(f"Commons does not answer ({why})")


def info(pages):
    out = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        artist = html.unescape(re.sub(r"<[^>]+>", "", m.get("Artist", {}).get("value", ""))).strip()
        if artist.startswith("Unknown author"):   # Commons repeats it in a hidden element
            artist = "Unknown author"
        out.append({"title": p["title"], "w": ii.get("width"), "h": ii.get("height"), "license": lic,
                    "artist": artist, "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "license_url": m.get("LicenseUrl", {}).get("value", ""), "free": bool(OK.match(lic))})
    return out


def search(q, width=1080):
    j = call({"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6,
              "gsrlimit": 12, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    return info(j.get("query", {}).get("pages", {}))


def get(title, out, width=1080):
    j = call({"action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    it = info(j["query"]["pages"])[0]
    if not it["thumb"]:
        raise SystemExit(f"Not found on Commons: {title}")
    if not it["free"]:
        raise SystemExit(f"Licence '{it['license']}' is not one this kit accepts: pick another photo")
    url = re.sub(r"^https://thumb\.wikimedia\.org/wikipedia/", "https://upload.wikimedia.org/wikipedia/", it["thumb"]).split("?")[0]
    why = ""
    for wait in (3, 10, 20, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                data = r.read()
            if data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG":
                break
            why = "not a JPEG or PNG"
        except OSError as e:
            why = str(e)
        time.sleep(wait)
    else:
        raise SystemExit(f"Download failed ({why}). On a 429 try later, or open {it['page']} in your browser and save the photo by hand")
    with open(out, "wb") as f:
        f.write(data)
    print(json.dumps({**it, "credit": f"{it['artist']}, {it['license']}, via Wikimedia Commons"}, ensure_ascii=False, indent=1))


def main(a):
    if len(a) < 2 or a[0] not in ("search", "get") or (a[0] == "get" and len(a) < 3):
        raise SystemExit(__doc__)
    if a[0] == "get":
        if a[1].startswith("pexels:"):
            import pexels
            return pexels.main(["get", *a[1:4]])
        return get(a[1], a[2], int(a[3]) if len(a) > 3 else 1600)
    try:
        found = search(a[1])
    except SystemExit as e:
        import pexels
        print(f"{e}. Trying Pexels.", file=sys.stderr)
        print("WARNING: generic photos. Never pass one off as a portrait of a specific person or company.")
        return pexels.main(["search", a[1]])
    for it in found:
        print(("OK " if it["free"] else "-- ") + f"{it['title']} | {it['w']}x{it['h']} | {it['license']} | {it['artist'][:40]}")


if __name__ == "__main__":
    main(sys.argv[1:])
