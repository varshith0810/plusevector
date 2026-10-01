"""Public source adapters. Each fetches key-free public data where possible,
never fabricates items, and reports its own status so the pipeline can keep
going when one source fails (RULES.md: external failures are not trend evidence).

X (Twitter) requires an API token even for read endpoints; the adapter reports
it as unconfigured unless X_BEARER_TOKEN is set in the environment.
"""
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from typing import Awaitable, Callable

import httpx

from lib.dates import utcnow

UA = "PulseVector/1.0 (public AI trend radar; research use)"

REDDIT_SUBREDDITS = ["MachineLearning", "LocalLLaMA", "singularity", "technology"]

FetchFn = Callable[[httpx.AsyncClient], Awaitable[list[dict]]]


def _dt(epoch: float) -> datetime:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).replace(tzinfo=None, microsecond=0)


def _parse_http_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=timezone.utc).replace(tzinfo=None)
    except ValueError:
        return None


def _parse_x_time(value: str | None) -> datetime | None:
    """X returns RFC3339, with or without fractional seconds."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None, microsecond=0)
    except ValueError:
        return None


async def fetch_reddit(client: httpx.AsyncClient) -> list[dict]:
    items: list[dict] = []
    headers = {"User-Agent": UA, "Accept": "application/json"}
    for sub in REDDIT_SUBREDDITS:
        resp = await client.get(
            f"https://www.reddit.com/r/{sub}/hot.json?limit=25&raw_json=1",
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        for child in data.get("data", {}).get("children", []):
            d = child.get("data", {})
            title = (d.get("title") or "").strip()
            if not title or d.get("stickied"):
                continue
            created = d.get("created_utc")
            items.append({
                "platform": "reddit",
                "external_id": f"r_{d.get('id')}",
                "title": title,
                "url": f"https://www.reddit.com{d.get('permalink', '')}",
                "author": d.get("author"),
                "published_at": _dt(created) if created else None,
                "engagement": int(d.get("ups") or 0),
                "snippet": (d.get("selftext") or "")[:280],
            })
    return items


async def fetch_x(client: httpx.AsyncClient) -> list[dict]:
    token = os.environ.get("X_BEARER_TOKEN", "").strip()
    if not token:
        # Honest status, never fabricated data.
        raise RuntimeError("X API token not configured (set X_BEARER_TOKEN to enable X ingestion)")
    resp = await client.get(
        "https://api.twitter.com/2/tweets/search/recent",
        params={
            "query": "(AI OR LLM OR \"machine learning\" OR agents) -is:retweet lang:en",
            "max_results": 50,
            "tweet.fields": "public_metrics,created_at,author_id",
            "expansions": "author_id",
            "user.fields": "username",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    body = resp.json()
    items: list[dict] = []
    includes = {u["id"]: u for u in body.get("includes", {}).get("users", [])}
    for t in body.get("data", []):
        metrics = t.get("public_metrics", {})
        published = _parse_x_time(t.get("created_at"))
        author = includes.get(t.get("author_id", ""), {}).get("username")
        text = " ".join((t.get("text") or "").split())
        if not text:
            continue
        items.append({
            "platform": "x",
            "external_id": f"x_{t.get('id')}",
            "title": text[:140],
            "url": f"https://x.com/{author or 'i'}/status/{t.get('id')}",
            "author": f"@{author}" if author else None,
            "published_at": published,
            "engagement": int(metrics.get("like_count", 0) + metrics.get("retweet_count", 0)),
            "snippet": text[:280],
        })
    return items


async def fetch_huggingface(client: httpx.AsyncClient) -> list[dict]:
    items: list[dict] = []

    papers_resp = await client.get(
        "https://huggingface.co/api/daily_papers", params={"limit": 30}
    )
    papers_resp.raise_for_status()
    for entry in papers_resp.json() or []:
        paper = entry.get("paper") or {}
        pid = paper.get("id")
        title = (paper.get("title") or "").strip()
        if not pid or not title:
            continue
        published = paper.get("publishedAt")
        published_dt = datetime.strptime(published, "%Y-%m-%dT%H:%M:%S.%fZ").replace(microsecond=0) if published else None
        items.append({
            "platform": "huggingface",
            "external_id": f"hf_paper_{pid}",
            "title": title,
            "url": f"https://huggingface.co/papers/{pid}",
            "author": ((paper.get("authors") or [{}])[0].get("name") if paper.get("authors") else None),
            "published_at": published_dt,
            "engagement": int(paper.get("upvotes") or 0),
            "snippet": (paper.get("summary") or "")[:280],
        })

    models_resp = await client.get(
        "https://huggingface.co/api/models",
        params={"sort": "trendingScore", "direction": -1, "limit": 25},
    )
    models_resp.raise_for_status()
    for m in models_resp.json() or []:
        mid = m.get("modelId") or m.get("id")
        if not mid:
            continue
        created = m.get("createdAt")
        published_dt = datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%fZ").replace(microsecond=0) if created else None
        tags = ", ".join((m.get("tags") or [])[:4])
        items.append({
            "platform": "huggingface",
            "external_id": f"hf_model_{mid}",
            "title": mid,
            "url": f"https://huggingface.co/{mid}",
            "author": mid.split("/")[0] if "/" in mid else None,
            "published_at": published_dt,
            "engagement": int(m.get("likes") or 0),
            "snippet": f"Model on Hugging Face. Tags: {tags}" if tags else "Trending model on Hugging Face.",
        })
    return items


async def fetch_github(client: httpx.AsyncClient) -> list[dict]:
    items: list[dict] = []
    since = (utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
    queries = [
        f"created:>{since} stars:>10",
        f"topic:ai created:>{since}",
    ]
    for q in queries:
        resp = await client.get(
            "https://api.github.com/search/repositories",
            params={"q": q, "sort": "stars", "order": "desc", "per_page": 25},
            headers={"Accept": "application/vnd.github+json", "User-Agent": UA},
        )
        resp.raise_for_status()
        for repo in resp.json().get("items", []):
            published = repo.get("created_at")
            published_dt = datetime.strptime(published, "%Y-%m-%dT%H:%M:%SZ") if published else None
            items.append({
                "platform": "github",
                "external_id": f"gh_{repo.get('id')}",
                "title": repo.get("full_name", ""),
                "url": repo.get("html_url", ""),
                "author": (repo.get("owner") or {}).get("login"),
                "published_at": published_dt,
                "engagement": int(repo.get("stargazers_count") or 0),
                "snippet": (repo.get("description") or "")[:280],
            })
    # de-duplicate within the adapter
    seen: set[str] = set()
    unique = []
    for it in items:
        if it["external_id"] in seen:
            continue
        seen.add(it["external_id"])
        unique.append(it)
    return unique


ARXIV_NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


async def fetch_arxiv(client: httpx.AsyncClient) -> list[dict]:
    resp = await client.get(
        "https://export.arxiv.org/api/query",
        params={
            "search_query": "(cat:cs.AI OR cat:cs.CL OR cat:cs.LG OR cat:cs.CV)",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": 40,
        },
        headers={"User-Agent": UA},
    )
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    items: list[dict] = []
    for entry in root.findall("atom:entry", ARXIV_NAMESPACES):
        arxiv_id = (entry.findtext("atom:id", default="", namespaces=ARXIV_NAMESPACES) or "").split("/abs/")[-1]
        title = (entry.findtext("atom:title", default="", namespaces=ARXIV_NAMESPACES) or "").strip()
        if not arxiv_id or not title:
            continue
        title = " ".join(title.split())
        published = entry.findtext("atom:published", namespaces=ARXIV_NAMESPACES)
        published_dt = datetime.strptime(published, "%Y-%m-%dT%H:%M:%SZ") if published else None
        summary = (entry.findtext("atom:summary", default="", namespaces=ARXIV_NAMESPACES) or "").strip()
        authors = [a.findtext("atom:name", namespaces=ARXIV_NAMESPACES) for a in entry.findall("atom:author", ARXIV_NAMESPACES)]
        items.append({
            "platform": "arxiv",
            "external_id": f"ax_{arxiv_id}",
            "title": title,
            "url": f"https://arxiv.org/abs/{arxiv_id}",
            "author": authors[0] if authors else None,
            "published_at": published_dt,
            "engagement": 0,
            "snippet": " ".join(summary.split())[:280],
        })
    return items


ADAPTERS: list[tuple[str, str, FetchFn]] = [
    ("reddit", "Reddit", fetch_reddit),
    ("x", "X", fetch_x),
    ("huggingface", "Hugging Face", fetch_huggingface),
    ("github", "GitHub", fetch_github),
    ("arxiv", "arXiv", fetch_arxiv),
]
