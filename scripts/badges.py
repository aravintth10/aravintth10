"""Put my public Credly badges into README.md between the BADGES markers."""
import html, json, re, urllib.request

URL = "https://www.credly.com/users/aravintth-t.d1fd8898/badges.json"
START, END = "<!-- BADGES:START -->", "<!-- BADGES:END -->"


def render(badges):
    rows = []
    for b in badges:
        template = b.get("badge_template", {})
        image = b.get("image_url") or template.get("image_url")
        if not image:
            continue
        name = html.escape(template.get("name", "Credly badge"))
        rows.append(f'  <a href="https://www.credly.com/badges/{b["id"]}">'
                    f'<img src="{html.escape(image)}" width="110" alt="{name}" title="{name}" /></a>')
    return "<p>\n" + "\n".join(rows) + "\n</p>" if rows else None


def main():
    req = urllib.request.Request(URL, headers={"Accept": "application/json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        block = render(json.load(res).get("data", []))
    if not block:
        raise SystemExit("no public badges found; README left as it is")
    readme = open("README.md", encoding="utf-8").read()
    if START not in readme or END not in readme:
        raise SystemExit("BADGES markers missing in README.md")
    new = re.sub(f"{START}.*?{END}", lambda _: f"{START}\n{block}\n{END}", readme, flags=re.S)
    open("README.md", "w", encoding="utf-8").write(new)
    print("badges updated")


if __name__ == "__main__":
    main()