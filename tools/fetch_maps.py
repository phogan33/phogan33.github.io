"""Download Local Falcon scan maps listed in maps.json and crop them to the pin grid.

Each scan's map is a public 1000x1000 PNG; the 11x11 pin grid sits at pixels 242-756,
so the crop keeps 208-790 for a small margin. Existing files are skipped.
"""
import io
import json
import pathlib
import sys
import urllib.request

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://lf-static-v2.localfalcon.com/image/{key}/7151a6f8d845824/"
BOX = (208, 208, 790, 790)


def main():
    maps = json.loads((ROOT / "maps.json").read_text())["maps"]
    made = 0
    for m in maps:
        out = ROOT / m["path"]
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(URL.format(key=m["key"]), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        im = Image.open(io.BytesIO(data))
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            im = Image.alpha_composite(bg, im)
        im.convert("RGB").crop(BOX).save(out, "JPEG", quality=85)
        made += 1
        print("saved", out.relative_to(ROOT))
    print(f"{made} new map(s)")


if __name__ == "__main__":
    sys.exit(main())
