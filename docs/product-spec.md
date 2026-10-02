# PulseVector Product Specification

## Purpose

PulseVector is a public, no-login radar for emerging AI and technology signals. It watches public sources and surfaces trends early with source links and plain-language explanations.

## Core pipeline

1. Ingest Reddit, X, Hugging Face, GitHub, and arXiv.
2. Normalize and deduplicate source items.
3. Cluster related items using deterministic keywords, bigrams, rare-keyword matching, and Jaccard similarity.
4. Admit a trend when it has at least two corroborating items or a single item with at least 150 engagement.
5. Calculate deterministic earliness and momentum scores.
6. Use Amazon Bedrock to generate title, summary, and why-it-is-trending text from clustered public items.
7. Cache enrichment by cluster signature and use deterministic fallback text when Bedrock fails.
8. Persist trends, raw items, run metadata, subscribers, and score history in MongoDB Atlas.
9. Remove stale or under-admitted trends.

## Public surfaces

- Ranked radar
- Newest signals
- Pipeline and source health
- Scoring model
- Trend dossier and score history
- Digest subscription and unsubscribe

## Data integrity

The product must never fabricate source items or represent an LLM-generated explanation as source evidence. Every displayed trend keeps links to the public source items that contributed to it.

## Vector note

The product name contains “Vector”, but the current implementation intentionally does not use embeddings or a vector database. Topic grouping is deterministic keyword/Jaccard clustering. Introducing a vector store would change product behavior and requires a separate product decision.
