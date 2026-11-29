import html
import json
import os
import re
import urllib.request

BASE_URL = "https://www.sentientmusings.com/essays?format=json"
ESSAYS_DIR = "essays"
os.makedirs(ESSAYS_DIR, exist_ok=True)

def strip_html(raw_html):
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", raw_html or "", flags=re.S)
    text = re.sub(r"<br\s*/?>|</p>|</div>|</h[1-6]>|</li>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()

all_items = []
offset = None

while True:
    url = f"{BASE_URL}&offset={offset}" if offset else BASE_URL
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    items = data.get("items", [])
    all_items.extend(items)

    pagination = data.get("pagination", {})
    offset = pagination.get("nextPageOffset")
    if not offset:
        break

index_entries = []
for item in all_items:
    slug = item.get("urlId") or item.get("fullUrl", "").strip("/").split("/")[-1] or "untitled"
    title = item.get("title", "Untitled")
    full_url = "https://www.sentientmusings.com" + item.get("fullUrl", "")
    body_text = strip_html(item.get("body", ""))

    md_path = os.path.join(ESSAYS_DIR, f"{slug}.txt")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"TITLE: {title}\nCANONICAL URL: {full_url}\n\n{body_text}\n")

    index_entries.append({
        "title": title,
        "slug": slug,
        "canonical_url": full_url,
        "raw_mirror_path": f"essays/{slug}.txt"
    })

with open("archive_index.json", "w", encoding="utf-8") as f:
    json.dump(index_entries, f, indent=2, ensure_ascii=False)

print(f"Synced {len(index_entries)} essays to {ESSAYS_DIR}/ and archive_index.json")
