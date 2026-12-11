#!/usr/bin/env python3
"""Fetch the Muse RSS feed, add the owner email YouTube requires, write feed.xml.

Run by .github/workflows/update-feed.yml. On fetch failure it exits non-zero
without touching feed.xml, so a bad run never wipes the feed.
"""
import sys
import urllib.request
import xml.etree.ElementTree as ET

SOURCE = "https://muse.ai/podcasts/feed/1554904931030798/64d8c83f-34d7-43ef-a8bf-e7601e61ab37"
SELF_URL = "https://owl08299.github.io/Wtnscast/feed.xml"
OWNER_EMAIL = "owl0923@gmail.com"
OUT = "feed.xml"

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd",
}
ET.register_namespace("atom", NS["atom"])
ET.register_namespace("itunes", NS["itunes"])


def main() -> int:
    req = urllib.request.Request(
        SOURCE,
        headers={"User-Agent": "Mozilla/5.0 (compatible; WtnscastFeedBot/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except Exception as exc:
        print(f"fetch failed: {exc}", file=sys.stderr)
        return 1
    root = ET.fromstring(data)
    channel = root.find("channel")
    if channel is None:
        print("no channel element in feed", file=sys.stderr)
        return 1

    owner = channel.find("itunes:owner", NS)
    if owner is None:
        owner = ET.SubElement(channel, f"{{{NS['itunes']}}}owner")
        name = ET.SubElement(owner, f"{{{NS['itunes']}}}name")
        name.text = "AI Daily with OwlMuse"
    email = owner.find("itunes:email", NS)
    if email is None:
        email = ET.SubElement(owner, f"{{{NS['itunes']}}}email")
    email.text = OWNER_EMAIL

    editor = channel.find("managingEditor")
    if editor is None:
        editor = ET.SubElement(channel, "managingEditor")
    editor.text = f"{OWNER_EMAIL} (Wilson and Albee)"

    link = channel.find("atom:link", NS)
    if link is None:
        link = ET.SubElement(channel, f"{{{NS['atom']}}}link")
    link.set("href", SELF_URL)
    link.set("rel", "self")
    link.set("type", "application/rss+xml")

    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    items = root.findall("channel/item")
    print(f"wrote {OUT} ({len(items)} episodes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
