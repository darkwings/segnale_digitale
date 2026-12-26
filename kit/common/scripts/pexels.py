#!/usr/bin/env python3
"""Free photos and clips from Pexels, when Wikimedia Commons has nothing or does not answer.

  python3 pexels.py status                       # does the key work?
  python3 pexels.py search "data center"         # vertical photos
  python3 pexels.py get 2014422 cover.jpg        # downloads the photo and prints the credit
  python3 pexels.py videos "stock market"        # vertical clips
  python3 pexels.py video 1234567 clip.mp4       # downloads the clip and prints the credit

The free key comes from pexels.com/api and goes in the PEXELS_API_KEY variable, never in a file you share.
Limits: 200 requests an hour, 20,000 a month.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.pexels.com/v1/"
UA = "Mozilla/5.0 (compatible; FacelessPageKit/1.0)"


class PexelsError(Exception):
    pass


def _open(url, headers=None, timeout=30):
    host = urllib.parse.urlparse(url).hostname or ""
    if not url.startswith("https://") or not host.endswith(".pexels.com"):
        raise PexelsError(f"Unexpected host: {host}")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})}), timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        why = {401: "Pexels key missing or not valid", 403: "refused by Pexels (key?)",
               404: "not found", 429: "Pexels request limit reached"}.get(e.code, f"HTTP error {e.code}")
        raise PexelsError(f"{why} [{host}]")
    except OSError as e:
        raise PexelsError(f"{host} not reachable: {e}")


def api(path, **params):
    key = os.environ.get("PEXELS_API_KEY")
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    return json.loads(_open(url, {"Authorization": key} if key else {}))


def search(q, orientation="portrait", n=12):
    return api("search", query=q, orientation=orientation, per_page=n)["photos"]


def videos(q, orientation="portrait", n=12):
    return api("videos/search", query=q, orientation=orientation, per_page=n)["videos"]


def _id(x):
    m = re.search(r"(\d+)/?$", str(x))
    if not m:
        raise PexelsError(f"Not a valid id: {x}")
    return m.group(1)


def get(pid, out, width=1600):
    p = api(f"photos/{_id(pid)}")
    data = _open(p["src"]["original"].split("?")[0] + f"?auto=compress&cs=tinysrgb&w={int(width)}", timeout=60)
    if data[:3] != b"\xff\xd8\xff" and data[:4] != b"\x89PNG":
        raise PexelsError("The downloaded file is not a JPEG or PNG photo")
    with open(out, "wb") as f:
        f.write(data)
    return {"id": p["id"], "page": p["url"], "alt": p.get("alt"), "file": out,
            "credit": f"{p['photographer']} / Pexels", "caption_credit": f"Photo by {p['photographer']} on Pexels"}


def pick(files):
    """Smallest mp4 whose short side is >= 1080; otherwise the largest one."""
    mp4 = [f for f in files if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
    if not mp4:
        raise PexelsError("No mp4 file for this clip")
    side = lambda f: min(f["width"], f["height"])
    big = [f for f in mp4 if side(f) >= 1080]
    return min(big, key=side) if big else max(mp4, key=side)


def video(vid, out):
    v = api(f"videos/videos/{_id(vid)}")
    f = pick(v["video_files"])
    data = _open(f["link"], timeout=180)
    if data[4:8] != b"ftyp":
        raise PexelsError("The downloaded file is not an mp4 video")
    with open(out, "wb") as h:
        h.write(data)
    return {"id": v["id"], "page": v["url"], "seconds": v["duration"], "size": f"{f['width']}x{f['height']}", "file": out,
            "credit": f"{v['user']['name']} / Pexels", "caption_credit": f"Video by {v['user']['name']} on Pexels"}


def main(a):
    if len(a) < 1 or a[0] not in ("status", "search", "videos", "get", "video") or len(a) < {"status": 1, "search": 2, "videos": 2}.get(a[0], 3):
        raise SystemExit(__doc__)
    try:
        if a[0] == "status":
            api("search", query="city", per_page=1)
            print("Pexels OK")
        elif a[0] == "search":
            for p in search(a[1]):
                print(f"pexels:{p['id']} | {p['width']}x{p['height']} | {p['photographer'][:40]} | {(p.get('alt') or '')[:90]}")
        elif a[0] == "videos":
            for v in videos(a[1]):
                print(f"pexels:{v['id']} | {v['width']}x{v['height']} | {v['duration']}s | {v['user']['name'][:40]} | {v['url']}")
        elif a[0] == "get":
            print(json.dumps(get(a[1], a[2], a[3] if len(a) > 3 else 1600), ensure_ascii=False))
        else:
            print(json.dumps(video(a[1], a[2]), ensure_ascii=False))
    except PexelsError as e:
        raise SystemExit(f"Pexels is not available: {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
