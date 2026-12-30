import json
import re
from urllib.request import Request, urlopen

VERSION = "0.2.0"
REPO = "CromBorw2e36/workstation-handover"


def version_parts(tag):
    if not re.fullmatch(r"v?[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Phiên bản trên GitHub chưa đúng định dạng.")
    return tuple(map(int, tag.lstrip("v").split(".")))


def latest_release():
    request = Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                      headers={"User-Agent": f"Ozigion/{VERSION}"})
    with urlopen(request, timeout=12) as response:
        release = json.load(response)
    tag = release["tag_name"]
    newer = version_parts(tag) > version_parts(VERSION)
    asset = f"Ozigion-{tag}-Windows-x64.zip"
    page = f"https://github.com/{REPO}/releases/tag/{tag}"
    if any(item["name"] == asset and item["state"] == "uploaded" for item in release["assets"]):
        return tag, newer, f"https://github.com/{REPO}/releases/download/{tag}/{asset}"
    return tag, newer, page
