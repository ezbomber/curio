"""Pull the public Roblox profile into the site: data/roblox.json + img/roblox_*.png (black and white).
Browsers can't call Roblox's API from another site (no CORS), so the site reads these files instead.
Run by .github/workflows/roblox.yml every day; run by hand with: python tools/roblox_sync.py"""
import io, json, pathlib, urllib.request
from PIL import Image, ImageOps

USERS = [11800063639, 3565282242, 3882587392]   # me, then the team (blur, vlael)
ROOT = pathlib.Path(__file__).resolve().parents[1]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "curio-site-sync"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def js(url):
    return json.loads(get(url))

def bw(png, out):
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    a = im.getchannel("A")
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    Image.merge("RGBA", (g, g, g, a)).save(out, optimize=True)

def sync(USER: int, suffix: str) -> dict:
    u = js(f"https://users.roblox.com/v1/users/{USER}")
    count = lambda k: js(f"https://friends.roblox.com/v1/users/{USER}/{k}/count")["count"]  # noqa: E731
    data = {
        "id": USER, "name": u["name"], "displayName": u["displayName"], "created": u["created"][:10],
        "description": u.get("description", ""), "friends": count("friends"), "followers": count("followers"),
        "following": count("followings"), "url": f"https://www.roblox.com/users/{USER}/profile",
    }
    for kind, size, out in [("avatar", "720x720", f"roblox_avatar{suffix}.png"), ("avatar-headshot", "420x420", f"roblox_head{suffix}.png")]:
        t = js(f"https://thumbnails.roblox.com/v1/users/{kind}?userIds={USER}&size={size}&format=Png&isCircular=false")["data"][0]
        if t.get("state") == "Completed":
            bw(get(t["imageUrl"]), ROOT / "img" / out)
    (ROOT / "data" / f"roblox{suffix}.json").write_text(json.dumps(data, indent=1) + "\n")
    return data


for i, uid in enumerate(USERS):
    print(sync(uid, "" if i == 0 else f"_{uid}"))
