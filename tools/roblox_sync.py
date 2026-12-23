"""Pull the public Roblox profile into the site: data/roblox.json + img/roblox_*.png (black and white).
Browsers can't call Roblox's API from another site (no CORS), so the site reads these files instead.
Run by .github/workflows/roblox.yml every day; run by hand with: python tools/roblox_sync.py"""
import io, json, pathlib, urllib.request
from PIL import Image, ImageOps

USER = 11800063639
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

u = js(f"https://users.roblox.com/v1/users/{USER}")
count = lambda k: js(f"https://friends.roblox.com/v1/users/{USER}/{k}/count")["count"]
data = {
    "id": USER, "name": u["name"], "displayName": u["displayName"], "created": u["created"][:10],
    "description": u.get("description", ""), "friends": count("friends"), "followers": count("followers"),
    "following": count("followings"), "url": f"https://www.roblox.com/users/{USER}/profile",
}
for kind, size, out in [("avatar", "720x720", "roblox_avatar.png"), ("avatar-headshot", "420x420", "roblox_head.png")]:
    t = js(f"https://thumbnails.roblox.com/v1/users/{kind}?userIds={USER}&size={size}&format=Png&isCircular=false")["data"][0]
    if t.get("state") == "Completed":
        bw(get(t["imageUrl"]), ROOT / "img" / out)
(ROOT / "data" / "roblox.json").write_text(json.dumps(data, indent=1) + "\n")
print(data)
