"""Core HTTP client, search paginator, and URL verifier for Mini-Web."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
import html
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


BASE_URL = "http://hahaton.cloudpark.site"
RETRYABLE_CODES = {429, 500, 502, 503, 504}


TOKEN_ENV_VARS = (
    "MINIW_API_KEY",
    "HACKATHON_TOKEN",
    "MINIWEB_API_KEY",
    "BEARER_TOKEN",
    "API_KEY",
)


def _read_dotenv_token() -> str:
    """Read token from a local .env file if present."""
    repo_root = Path(__file__).resolve().parent.parent
    for candidate in (Path.cwd() / ".env", repo_root / ".env"):
        if not candidate.is_file():
            continue
        for raw_line in candidate.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.removeprefix("export ").strip()
            val = val.strip().strip("\"'")
            if key in TOKEN_ENV_VARS and val and val != "your_bearer_token_here":
                return val
    return ""


def resolve_token(explicit_token: str | None = None) -> str:
    """Resolve the Bearer token from CLI flag, environment variables, or .env."""
    if explicit_token and explicit_token.strip():
        return explicit_token.strip()
    for var in TOKEN_ENV_VARS:
        val = os.environ.get(var, "").strip()
        if val and val != "your_bearer_token_here":
            return val
    dotenv_val = _read_dotenv_token()
    if dotenv_val:
        return dotenv_val
    raise RuntimeError(
        "Missing Mini-Web API token. Set MINIW_API_KEY (or copy .env.example to .env) "
        "or pass --token."
    )


def _strip_tags(fragment: str) -> str:
    """Convert an HTML fragment into normalized plain text."""
    cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S | re.I)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return re.sub(r"\s+", " ", html.unescape(cleaned)).strip()


@dataclass(frozen=True)
class SearchResult:
    """Single result item returned by the Mini-Web search engine."""

    url: str
    title: str


class MiniWebClient:
    """Polite authenticated HTTP client with exponential backoff and optional disk cache."""

    def __init__(
        self,
        token: str | None = None,
        cache_dir: str | Path | None = None,
        max_workers: int = 3,
        timeout: int = 15,
    ) -> None:
        self.token = resolve_token(token)
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.max_workers = max(1, min(max_workers, 4))
        self.timeout = timeout
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, url: str, suffix: str) -> Path | None:
        if not self.cache_dir:
            return None
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
        return self.cache_dir / f"{digest}{suffix}"

    def fetch_bytes(self, url: str, use_cache: bool = True) -> tuple[int, bytes]:
        """Fetch raw bytes from a Mini-Web URL with retries on transient errors."""
        cpath = self._cache_path(url, ".bin") if use_cache else None
        if cpath and cpath.exists():
            return 200, cpath.read_bytes()

        last_err: Exception | None = None
        for attempt in range(4):
            req = urllib.request.Request(
                url,
                headers={"Authorization": f"Bearer {self.token}"},
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = resp.read()
                    if cpath:
                        cpath.write_bytes(data)
                    return resp.status, data
            except urllib.error.HTTPError as exc:
                if exc.code not in RETRYABLE_CODES or attempt == 3:
                    return exc.code, b""
                last_err = exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_err = exc
                if attempt == 3:
                    raise RuntimeError(f"Failed to fetch {url}: {last_err}") from exc
            time.sleep(0.6 * (2**attempt))

        raise RuntimeError(f"Failed to fetch {url}: {last_err}")

    def fetch_html(self, url: str, use_cache: bool = True) -> tuple[int, str]:
        """Fetch decoded UTF-8 HTML for a Mini-Web URL."""
        status, raw = self.fetch_bytes(url, use_cache=use_cache)
        return status, raw.decode("utf-8", errors="replace")

    def check_status(self, url: str) -> int:
        """Return HTTP status code for a URL without disk caching."""
        status, _ = self.fetch_bytes(url, use_cache=False)
        return status

    def extract_page(self, url: str) -> dict[str, object]:
        """Fetch a page and extract main text, links, and image URLs."""
        status, page_html = self.fetch_html(url)
        if status != 200:
            return {"url": url, "status": status, "text": "", "links": [], "images": []}

        main_match = re.search(r"<main>(.*?)</main>", page_html, re.S | re.I)
        scope = main_match.group(1) if main_match else page_html
        parsed = urllib.parse.urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"

        links: list[str] = []
        for href in re.findall(r'href="([^"]+)"', scope):
            links.append(urllib.parse.urljoin(origin, html.unescape(href)))

        images: list[str] = []
        for src in re.findall(r'src="([^"]+)"', scope):
            images.append(urllib.parse.urljoin(origin, html.unescape(src)))

        title_match = re.search(r"<title>(.*?)</title>", page_html, re.S | re.I)
        return {
            "url": url,
            "status": status,
            "title": _strip_tags(title_match.group(1)) if title_match else "",
            "text": _strip_tags(scope),
            "links": list(dict.fromkeys(links)),
            "images": list(dict.fromkeys(images)),
        }

    def download_image(self, url: str, out_path: str | Path) -> Path:
        """Download an image URL to out_path and return the saved path."""
        status, data = self.fetch_bytes(url)
        if status != 200 or not data:
            raise RuntimeError(f"Failed to download image {url} (HTTP {status})")
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return target

    def search(
        self,
        query: str,
        max_pages: int = 5,
        verify_exact: bool = False,
    ) -> list[SearchResult]:
        """Paginate search results on the Mini-Web index.

        Note: the search engine silently falls back from AND to OR and uses stem
        matching. Pass verify_exact=True on multi-word queries to fetch each page
        and keep only results containing the exact case-insensitive substring.
        """
        results: list[SearchResult] = []
        seen_urls: set[str] = set()
        encoded = urllib.parse.quote(query)

        for page in range(1, max_pages + 1):
            url = f"{BASE_URL}/?q={encoded}&p={page}"
            status, body = self.fetch_html(url)
            if status != 200:
                break

            items = re.findall(r'<a[^>]+href="(http://[^"]+)"[^>]*>(.*?)</a>', body, re.S)
            page_hits = [
                (urllib.parse.urljoin(BASE_URL, u), _strip_tags(t))
                for u, t in items
                if "hahaton.cloudpark.site" in u and "/?q=" not in u
            ]
            for hit_url, title in page_hits:
                if hit_url not in seen_urls:
                    seen_urls.add(hit_url)
                    results.append(SearchResult(url=hit_url, title=title))
            if len(page_hits) < 20:
                break

        if not verify_exact or not results:
            return results

        needle = query.lower()

        def _has_exact(item: SearchResult) -> SearchResult | None:
            st, html_text = self.fetch_html(item.url)
            if st == 200 and needle in _strip_tags(html_text).lower():
                return item
            return None

        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            checked = list(pool.map(_has_exact, results))
        return [item for item in checked if item is not None]

    def check_urls(self, urls: list[str]) -> list[tuple[int, str]]:
        """Check HTTP status codes for a batch of URLs using polite concurrency."""
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            statuses = list(pool.map(self.check_status, urls))
        return list(zip(statuses, urls))


def fetch_case_brief(timeout: int = 15) -> str:
    """Fetch the unauthenticated hackathon landing page to read the case brief."""
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/", timeout=timeout) as resp:
                raw_html = resp.read().decode("utf-8", errors="replace")
            cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
            lines = [
                re.sub(r"\s+", " ", html.unescape(line)).strip()
                for line in re.sub(r"<[^>]+>", "\n", cleaned).splitlines()
            ]
            return "\n".join(line for line in lines if line)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            time.sleep(0.6 * (2**attempt))
    raise RuntimeError(f"Failed to fetch case brief from {BASE_URL}/: {last_err}")


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Mini-Web search, page inspection, and URL verification."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Mini-Web HTTP & Search CLI")
    parser.add_argument("--token", help="Bearer token (defaults to MINIW_API_KEY env var)")
    parser.add_argument("--cache-dir", help="Optional directory for cached responses")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("case-brief", help="Read the unauthenticated landing page & case brief")

    p_search = sub.add_parser("search", help="Search the Mini-Web index")
    p_search.add_argument("query", help="Search query string")
    p_search.add_argument("--max-pages", type=int, default=3)
    p_search.add_argument("--exact", action="store_true", help="Verify exact phrase on each page")

    p_fetch = sub.add_parser("fetch", help="Fetch and parse a page")
    p_fetch.add_argument("url", help="Target URL")

    p_check = sub.add_parser("check-urls", help="Verify HTTP status for URLs or URLs in a Markdown file")
    p_check.add_argument("--from-file", help="Extract all http:// URLs from a file")
    p_check.add_argument("urls", nargs="*", help="Explicit URLs to check")

    args = parser.parse_args(argv)
    if args.cmd == "case-brief":
        print(fetch_case_brief())
        return 0

    client = MiniWebClient(token=args.token, cache_dir=args.cache_dir)

    if args.cmd == "search":
        hits = client.search(args.query, max_pages=args.max_pages, verify_exact=args.exact)
        print(f"Results ({len(hits)}):")
        for item in hits:
            print(f"  {item.url} | {item.title}")
        return 0

    if args.cmd == "fetch":
        info = client.extract_page(args.url)
        print(f"STATUS: {info['status']}")
        print(f"TITLE:  {info.get('title', '')}")
        print(f"IMAGES: {info['images']}")
        print(f"LINKS:  {info['links']}")
        print(f"TEXT:   {info['text']}")
        return 0 if info["status"] == 200 else 1

    urls = list(args.urls)
    if args.from_file:
        raw_text = Path(args.from_file).read_text(encoding="utf-8")
        urls.extend(re.findall(r"https?://[^\s)>\]`\"']+", raw_text))
    dedup_urls = list(dict.fromkeys(urls))
    if not dedup_urls:
        print("No URLs provided.", file=sys.stderr)
        return 1

    statuses = client.check_urls(dedup_urls)
    failed = 0
    for code, u in statuses:
        if code != 200:
            failed += 1
        print(f"  [{code}] {u}")
    print(f"Checked {len(statuses)} URLs, failures={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
