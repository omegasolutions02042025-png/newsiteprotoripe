"""Import an archived page snapshot into editable local HTML files.

The source is read-only. This is a one-time importer and refuses to overwrite
an existing pages directory, which may contain the user's edits.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
LOCAL_HOSTS = {"www.devlane.com", "devlane.com"}
CHAT_HTML = '''
<section class="chat snapshot-assistant" aria-label="Website assistant">
 <button class="chat-toggle" type="button" aria-expanded="false" aria-controls="chat-panel"><span aria-hidden="true">✳</span><span>Ask us</span></button>
 <div id="chat-panel" class="chat-panel" hidden>
  <div class="chat-header"><div><span class="chat-logo">✳</span><div><strong>Nearshore assistant</strong><small>Here to help you explore</small></div></div><button class="chat-close" type="button" aria-label="Close assistant">×</button></div>
  <div class="chat-messages" aria-live="polite" aria-relevant="additions"></div>
  <div class="chat-options" aria-label="Suggested replies"></div>
  <form class="chat-form" hidden><label class="snapshot-visually-hidden" for="chat-input">Tell us what you need</label><input id="chat-input" maxlength="400" placeholder="Type your answer…" autocomplete="off"><button type="submit" aria-label="Send message">↗</button></form>
  <div class="chat-note">Prototype · no messages are sent</div>
 </div>
</section>
'''


def local_path(url: str) -> str:
    return urlsplit(url).path.rstrip("/") or "/"


def snapshot_path(path: str) -> Path:
    if not re.fullmatch(r"/[A-Za-z0-9_./%-]*", path) or any(part in {".", ".."} for part in path.split("/")):
        raise ValueError(f"Unsafe page path: {path!r}")
    return Path("index.html" if path == "/" else path.lstrip("/") + ".html")


def rewrite_page(content: bytes, base_url: str, paths: set[str]) -> str:
    soup = BeautifulSoup(content, "html.parser")
    if not soup.html or not soup.head or not soup.body:
        raise ValueError(f"Incomplete HTML for {base_url}")

    # Snapshots are untrusted third-party HTML. Keep page content and styles,
    # but don't run third-party code or load third-party interactive frames.
    for element in soup.find_all(["script", "iframe", "object", "embed", "base"]):
        element.decompose()
    for element in soup.find_all(True):
        for attr in list(element.attrs):
            if attr.lower().startswith("on") or attr.lower() in {"srcdoc", "formaction"}:
                del element.attrs[attr]
    for meta in soup.find_all("meta", attrs={"http-equiv": True}):
        if meta.get("http-equiv", "").lower() == "refresh":
            meta.decompose()
    for element in soup.find_all("link", rel=lambda v: v and "canonical" in v):
        element.decompose()

    for link in soup.find_all("a", href=True):
        href = link["href"].strip()
        if not href or href.startswith("#"):
            if link.has_attr("data-booking-open") or link.has_attr("data-button-book"):
                link["href"] = "/book-a-call"
            continue
        absolute = urlsplit(urljoin(base_url, href))
        if absolute.scheme.lower() not in {"http", "https", "mailto", "tel"}:
            del link["href"]
            continue
        if absolute.hostname and absolute.hostname.lower() in LOCAL_HOSTS:
            path = absolute.path.rstrip("/") or "/"
            # Unknown pages remain on the original site instead of pretending
            # that they were archived in this prototype.
            if path in paths:
                link["href"] = urlunsplit(("", "", path, absolute.query, absolute.fragment))
            else:
                link["href"] = absolute.geturl()
        elif absolute.scheme in {"http", "https"}:
            link["href"] = absolute.geturl()
        if link.get("target") == "_blank":
            link["rel"] = ["noopener", "noreferrer"]

    # Make relative source assets continue to point at their original host.
    for element in soup.find_all(["img", "source", "video", "audio", "link"]):
        for attr in ("src", "poster", "href"):
            value = element.get(attr)
            if value and not value.startswith(("#", "data:", "http:", "https:", "//")):
                element[attr] = urljoin(base_url, value)
    for form in soup.find_all("form"):
        form.attrs.pop("action", None)
        form["data-snapshot-disabled"] = "true"
        for field in form.find_all(["input", "select", "textarea", "button"]):
            field["disabled"] = "disabled"
        note = soup.new_tag("p", attrs={"class": "snapshot-form-note"})
        note.string = "This form is disabled in the local prototype."
        form.insert_before(note)

    viewport = soup.new_tag("meta", attrs={"name": "robots", "content": "noindex, nofollow"})
    soup.head.append(viewport)
    stylesheet = soup.new_tag("link", rel="stylesheet", href="/prototype-static/snapshot.css")
    soup.head.append(stylesheet)
    footer = BeautifulSoup(CHAT_HTML, "html.parser")
    soup.body.append(footer)
    directory = soup.new_tag("a", href="/__pages", attrs={"class": "snapshot-directory"})
    directory.string = "Все страницы"
    soup.body.append(directory)
    for src in ("/prototype-static/chat.js", "/prototype-static/snapshot.js"):
        script = soup.new_tag("script", src=src)
        script["defer"] = ""
        soup.body.append(script)
    return str(soup)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Research directory containing manifest.json and pages/html")
    args = parser.parse_args()
    output = ROOT / "pages"
    if output.exists():
        raise SystemExit(f"Refusing to overwrite existing pages: {output}")
    records = json.loads((args.source / "manifest.json").read_text(encoding="utf-8"))
    records = [record for record in records if "html" in record]
    paths = {local_path(record["url"]) for record in records}
    if len(paths) != len(records):
        raise SystemExit("Duplicate normalized paths in manifest")
    for record in records:
        path = local_path(record["url"])
        source = args.source / "pages" / record["html"]
        destination = output / snapshot_path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rewrite_page(source.read_bytes(), record.get("final_url") or record["url"], paths), encoding="utf-8")
    print(f"Imported {len(records)} editable HTML pages into {output}")


if __name__ == "__main__":
    main()
