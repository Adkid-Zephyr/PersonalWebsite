import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).parents[1]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag not in {"a", "img", "script", "link"}:
            return
        attributes = dict(attrs)
        value = attributes.get("href") or attributes.get("src")
        if value:
            self.links.append(value)


class LocalLinkTests(unittest.TestCase):
    def test_local_links_resolve(self):
        missing = []
        for page in ROOT.glob("*.html"):
            parser = LinkParser()
            parser.feed(page.read_text(encoding="utf-8"))
            for link in parser.links:
                parsed = urlsplit(link)
                if parsed.scheme or parsed.netloc or link.startswith(("#", "mailto:")):
                    continue
                target = (page.parent / parsed.path).resolve()
                if parsed.path and not target.exists():
                    missing.append(f"{page.name}: {link}")
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
