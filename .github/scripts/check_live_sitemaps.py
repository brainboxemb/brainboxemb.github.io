"""Verify the deployed public sitemap endpoints, independently of source CI."""
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

BASE = "https://brainboxemb.github.io/"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
EXPECTED = {
    BASE + "sitemap-home.xml": BASE,
    BASE + "notes/sitemap.xml": BASE + "notes/",
    BASE + "lib.py.cad.cbpf/sitemap.xml": BASE + "lib.py.cad.cbpf/",
    BASE + "2026-011-04.cad.cbpf.catalog/sitemap.xml": BASE + "2026-011-04.cad.cbpf.catalog/",
}


def fetch(url):
    request = Request(url, headers={"User-Agent": "BrainboxEmb SEO verification/1.0"})
    with urlopen(request, timeout=15) as response:
        print(f"{response.status} {response.headers.get('Content-Type')} {response.geturl()}", flush=True)
        assert response.status == 200 and response.geturl() == url, url
        return response.read()


def main():
    robots = fetch(BASE + "robots.txt").decode("utf-8")
    assert "Sitemap: " + BASE + "sitemap.xml" in robots.splitlines()
    root = ET.fromstring(fetch(BASE + "sitemap.xml"))
    assert root.tag == NS + "sitemapindex", root.tag
    locations = [node.text for node in root.findall(NS + "sitemap/" + NS + "loc")]
    assert len(locations) == len(EXPECTED) and set(locations) == set(EXPECTED), locations
    total = 0
    for url, prefix in EXPECTED.items():
        root = ET.fromstring(fetch(url))
        assert root.tag == NS + "urlset", root.tag
        pages = [node.text for node in root.findall(NS + "url/" + NS + "loc")]
        assert pages and len(pages) == len(set(pages)), url
        for page in pages:
            assert page and page.startswith(prefix), page
            if prefix != BASE:
                relative = urlsplit(page).path.removeprefix(urlsplit(prefix).path)
                assert relative.split("/")[0] not in {"dev", "exp", "test", "pr"}, page
        if prefix == BASE:
            assert pages == [BASE], pages
        print(f"{len(pages)} URLs in {url}", flush=True)
        total += len(pages)
    print(f"Verified {total} public sitemap URLs (membership, not individual page fetches).")


if __name__ == "__main__":
    main()
