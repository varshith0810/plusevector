"""Lightweight keyword extraction and clustering for trend detection.

No external NLP dependency: token-based extraction with a stopword list and
Jaccard-style clustering. Deterministic: same input -> same clusters.
"""
import hashlib
import re
from collections import Counter
from datetime import datetime

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "has", "have",
    "how", "in", "into", "is", "it", "its", "just", "like", "my", "new", "not", "of", "on",
    "or", "our", "out", "over", "own", "show", "so", "some", "than", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "to", "up", "was", "we", "were", "what",
    "when", "which", "who", "why", "will", "with", "you", "your", "can", "get", "got", "one",
    "two", "via", "using", "use", "used", "about", "after", "all", "also", "any", "because",
    "been", "before", "being", "between", "both", "did", "do", "does", "done", "each", "even",
    "every", "first", "here", "him", "his", "i", "if", "im", "ive", "let", "make", "made",
    "many", "more", "most", "much", "no", "now", "off", "only", "other", "should", "since",
    "still", "such", "take", "took", "too", "very", "want", "way", "well", "went", "whats",
    "without", "would", "yet", "vs", "etc", "com", "http", "https", "www", "html", "org",
    "github", "reddit", "arxiv", "huggingface", "hugging", "face", "paper", "papers", "repo",
    "repository", "thread", "post", "video", "watch", "says", "said", "announce", "announcing",
    "release", "released", "introducing", "launch", "launched", "today", "yesterday",
}

TOKEN_RE = re.compile(r"[a-z][a-z0-9+#\-]{1,}")


def extract_keywords(text: str) -> list[str]:
    tokens = TOKEN_RE.findall(text.lower())
    keywords = []
    for tok in tokens:
        tok = tok.strip("-")
        if len(tok) < 2 or tok in STOPWORDS or tok.isdigit():
            continue
        keywords.append(tok)
    # adjacent non-stopword bigrams capture phrases like "test time", "world model"
    bigrams = []
    for a, b in zip(tokens, tokens[1:]):
        if a in STOPWORDS or b in STOPWORDS or a.isdigit() or b.isdigit():
            continue
        bigrams.append(f"{a} {b}")
    return keywords + bigrams


def top_keywords(keyword_lists: list[list[str]], max_keywords: int = 5) -> list[str]:
    """Most frequent significant keywords across a cluster's items.

    A keyword is 'significant' when it appears in more than one item and is not
    near-universal (present in >60% of items) — that filters generic terms.
    """
    n = len(keyword_lists)
    if n == 0:
        return []
    df: Counter = Counter()
    for kws in keyword_lists:
        df.update(set(kws))
    significant = [kw for kw, freq in df.items() if freq > 1 and freq <= max(1, int(0.6 * n))]
    significant.sort(key=lambda kw: (-df[kw], kw))
    return significant[:max_keywords]


def cluster_signature(top_kws: list[str], external_ids: list[str]) -> str:
    basis = "|".join(sorted(top_kws)) if top_kws else "|".join(sorted(external_ids)[:3])
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:16]


def cluster_items(items: list[dict]) -> list[list[dict]]:
    """Union-find clustering: two items share a cluster when their keyword sets
    overlap enough (Jaccard >= 0.28) or they share a rare strong keyword."""
    n = len(items)
    if n == 0:
        return []
    kwsets = [set(extract_keywords(f"{it.get('title', '')} {it.get('snippet', '')}")) for it in items]
    df: Counter = Counter()
    for kws in kwsets:
        df.update(kws)

    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[max(ri, rj)] = min(ri, rj)

    for i in range(n):
        for j in range(i + 1, n):
            shared = kwsets[i] & kwsets[j]
            if not shared:
                continue
            strong_shared = any(kw for kw in shared if df[kw] <= max(2, int(0.25 * n)))
            union_sz = len(kwsets[i] | kwsets[j])
            jac = len(shared) / union_sz
            if (strong_shared and jac >= 0.12) or jac >= 0.28:
                union(i, j)

    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return [[items[i] for i in idxs] for idxs in groups.values()]
