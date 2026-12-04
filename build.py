#!/usr/bin/env python3
"""Build the public parent-facing bus timetable page from the extracted data."""
import json, pathlib, re
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "template.html"

trips = json.load(open(ROOT.parent / "BUS_TRIPS.json", encoding="utf-8"))
stops = json.load(open(ROOT.parent / "QUICK_STOPS.json", encoding="utf-8"))
names = json.load(open(ROOT.parent / "BUS_NAMES.json", encoding="utf-8"))

html = SRC.read_text(encoding="utf-8")
html = html.replace("/*__BUS_TRIPS__*/[]", "/*__BUS_TRIPS__*/" + json.dumps(trips, ensure_ascii=False, separators=(",", ":")))
html = html.replace("/*__QUICK_STOPS__*/[]", "/*__QUICK_STOPS__*/" + json.dumps(stops, ensure_ascii=False, separators=(",", ":")))
html = html.replace("/*__BUS_NAMES__*/{}", "/*__BUS_NAMES__*/" + json.dumps(names, ensure_ascii=False, separators=(",", ":")))
assert "__BUS" not in html.replace("__BUS_TRIPS__", "").replace("__QUICK_STOPS__", "").replace("__BUS_NAMES__", "")
(ROOT / "index.html").write_text(html, encoding="utf-8")

# --- icons -----------------------------------------------------------------
def icon(size, padding_ratio=0.0):
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(S * 0.22)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=(45, 90, 61, 255))
    # bus body
    x0, y0 = S * 0.20, S * 0.26
    x1, y1 = S * 0.80, S * 0.72
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(S * 0.07), fill=(255, 255, 255, 255))
    # windows
    wy0, wy1 = y0 + S * 0.075, y0 + S * 0.28
    d.rounded_rectangle([x0 + S * 0.06, wy0, x0 + S * 0.30, wy1], radius=int(S * 0.025), fill=(45, 90, 61, 255))
    d.rounded_rectangle([x0 + S * 0.35, wy0, x0 + S * 0.54, wy1], radius=int(S * 0.025), fill=(45, 90, 61, 255))
    d.rounded_rectangle([x0 + S * 0.59, wy0, x0 + S * 0.74, wy1], radius=int(S * 0.025), fill=(45, 90, 61, 255))
    # wheels
    for cx in (x0 + S * 0.17, x1 - S * 0.17):
        d.ellipse([cx - S * 0.075, y1 - S * 0.05, cx + S * 0.075, y1 + S * 0.10], fill=(45, 90, 61, 255))
        d.ellipse([cx - S * 0.035, y1 - S * 0.01, cx + S * 0.035, y1 + S * 0.06], fill=(255, 255, 255, 255))
    return img.resize((size, size), Image.LANCZOS)

for size, name in [(180, "icon-180.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
    icon(size).save(ROOT / name)

svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="책나무 차량 시간표">
  <rect width="512" height="512" rx="113" fill="#2D5A3D"/>
  <rect x="102" y="133" width="308" height="236" rx="36" fill="#ffffff"/>
  <rect x="133" y="171" width="123" height="105" rx="13" fill="#2D5A3D"/>
  <rect x="281" y="171" width="97" height="105" rx="13" fill="#2D5A3D"/>
  <circle cx="189" cy="343" r="38" fill="#2D5A3D"/><circle cx="189" cy="343" r="17" fill="#ffffff"/>
  <circle cx="323" cy="343" r="38" fill="#2D5A3D"/><circle cx="323" cy="343" r="17" fill="#ffffff"/>
</svg>
"""
(ROOT / "icon.svg").write_text(svg, encoding="utf-8")

manifest = {
    "name": "책나무 독서논술학원 산동점 차량 시간표",
    "short_name": "책나무 차량",
    "description": "산동점 블랙·퍼플·그린 차량 시간표",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#FAF8F4",
    "theme_color": "#2D5A3D",
    "lang": "ko",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}
    ],
}
(ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("built", (ROOT / "index.html").stat().st_size, "bytes;", len(trips), "trips")
