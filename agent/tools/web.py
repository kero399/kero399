"""Web browsing and search tools."""

import json
import urllib.parse
import urllib.request
import html
import re


def _fetch_url(url: str, timeout: int = 10) -> str:
    """Fetch raw content from a URL."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        charset = "utf-8"
        content_type = response.headers.get_content_type() or ""
        if "charset=" in response.headers.get("Content-Type", ""):
            charset = response.headers.get_param("charset") or "utf-8"
        return response.read().decode(charset, errors="replace")


def _html_to_text(html_content: str) -> str:
    """Convert HTML to plain text (simple implementation)."""
    # Remove script and style blocks
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html_content, flags=re.DOTALL | re.IGNORECASE)
    # Replace common block tags with newlines
    text = re.sub(r"<(br|p|div|h[1-6]|li|tr)[^>]*>", "\n", text, flags=re.IGNORECASE)
    # Remove all remaining tags
    text = re.sub(r"<[^>]+>", "", text)
    # Decode HTML entities
    text = html.unescape(text)
    # Collapse excessive whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def browse_web(url: str) -> dict:
    """
    Browse a webpage and return its text content.

    Args:
        url: The URL to browse.

    Returns:
        dict with 'url', 'title', and 'content' keys.
    """
    try:
        raw = _fetch_url(url)
        # Extract title
        title_match = re.search(r"<title[^>]*>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
        title = html.unescape(title_match.group(1).strip()) if title_match else url
        content = _html_to_text(raw)
        # Limit content length
        if len(content) > 8000:
            content = content[:8000] + "\n\n[... content truncated ...]"
        return {"url": url, "title": title, "content": content}
    except Exception as exc:
        return {"url": url, "title": "", "content": f"Error fetching URL: {exc}"}


def search_web(query: str) -> dict:
    """
    Search the web using DuckDuckGo and return results.

    Args:
        query: The search query.

    Returns:
        dict with 'query' and 'results' (list of dicts with title, url, snippet).
    """
    try:
        encoded = urllib.parse.quote_plus(query)
        # Use DuckDuckGo HTML endpoint (no API key needed)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"
        raw = _fetch_url(url)

        results = []
        # Parse result blocks
        blocks = re.findall(
            r'<a[^>]+class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?'
            r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
            raw,
            re.DOTALL | re.IGNORECASE,
        )
        for href, title_raw, snippet_raw in blocks[:8]:
            # DuckDuckGo uses redirect URLs; extract actual URL
            actual_url = href
            if "uddg=" in href:
                m = re.search(r"uddg=([^&]+)", href)
                if m:
                    actual_url = urllib.parse.unquote_plus(m.group(1))
            results.append(
                {
                    "title": html.unescape(re.sub(r"<[^>]+>", "", title_raw)).strip(),
                    "url": actual_url,
                    "snippet": html.unescape(re.sub(r"<[^>]+>", "", snippet_raw)).strip(),
                }
            )

        if not results:
            return {"query": query, "results": [], "note": "No results found or search engine blocked."}
        return {"query": query, "results": results}
    except Exception as exc:
        return {"query": query, "results": [], "error": str(exc)}
