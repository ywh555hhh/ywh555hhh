"""Read the owner's public collections. Download only the assets used by this card."""
import concurrent.futures
import hashlib
import json
import subprocess
import re
import time
import urllib.request
from pathlib import Path
from shuffle import choose

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
# Vertical portrait crops only. Order always comes from AniList.
CROP_Y = {120649:35, 203384:28, 188783:28, 67067:26,
          312796:35, 302094:20, 302095:32, 257562:28}
CAST_SIZE = 8
REPO = "ywh555hhh/EmoGdream"


def read(url, payload=None, limit=5_000_000, attempts=3):
    headers = {"User-Agent":"WayneProfileCard/1.0"}
    if payload:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, headers=headers,
        data=json.dumps(payload).encode() if payload else None)
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                data = response.read(limit + 1)
            if not data or len(data) > limit:
                raise ValueError("Unexpected asset size")
            return data
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)


def favorites():
    query = """query($limit:Int!){User(name:"wayneE"){
        favourites{characters(page:1,perPage:$limit){
        nodes{id name{first full} image{large}}}}}}"""
    payload = {"query":query, "variables":{"limit":CAST_SIZE}}
    response = json.loads(read("https://graphql.anilist.co",payload))
    if response.get("errors"):
        raise ValueError("Incomplete AniList response")
    return response["data"]["User"]["favourites"]["characters"]["nodes"]


def select_people(nodes):
    for node in nodes[:CAST_SIZE]:
        yield node, CROP_Y.get(node["id"],30)


def portraits():
    nodes = favorites()
    def download(pair):
        node,pos = pair
        url = node["image"]["large"]
        if not re.fullmatch(r"https://[a-zA-Z0-9.-]+\.anilist\.co/[^ ]+", url):
            raise ValueError("Unknown portrait host")
        raw = read(url)
        if not raw.startswith((b"\xff\xd8", b"\x89PNG", b"RIFF")):
            raise ValueError("Invalid character art")
        key = int(node["id"])
        (BUILD / f"{key}.img").write_bytes(raw)
        return key, node["name"]["first"] or node["name"]["full"], pos
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        result = list(pool.map(download, select_people(nodes)))
    print("AniList display order:", [name for _,name,_ in result])
    return result


def stickers(day):
    tree = json.loads(subprocess.check_output(["gh","api",f"repos/{REPO}/git/trees/master?recursive=1"]))
    if tree.get("truncated"):
        raise ValueError("Incomplete EmoGdream tree")
    items = {}
    for item in tree["tree"]:
        path = item["path"]
        if re.fullmatch(r"public/stickers/[\w-]+/[\w-]+\.webp", path, re.ASCII):
            items[Path(path).stem] = item
    names = choose(day, sorted(items))
    def download(name):
        item = items[name]
        raw = read(f"https://raw.githubusercontent.com/{REPO}/{tree['sha']}/{item['path']}")
        digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if digest != item["sha"] or raw[8:12] != b"WEBP" or b"ANIM" not in raw[:100]:
            raise ValueError("Invalid sticker")
        (BUILD / (name + ".webp")).write_bytes(raw)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(download, names))
    print("EmoGdream stickers:",len(items), "selected:",len(names))
    return names

