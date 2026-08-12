# Most difficult problem

Keeping typo search and meaning search fast on a CPU-only, ~4 GB machine without calling the internet.

If every keystroke re-embedded 5,500 products, search would miss the one-second budget. If we used only `pg_trgm`, queries like “something to carry my laptop” would fail. If we used only embeddings, short typos like “nik shose” would be weaker.

The fix is a two-stage hybrid:

1. Precompute MiniLM vectors once and search them with a single numpy matrix-vector multiply.
2. Pull a second candidate set from PostgreSQL trigram similarity.
3. Merge the sets and apply an explicit weighted rank (exact, prefix, fuzzy, semantic) instead of returning a library’s raw order.

That keeps catalog embedding work off the request path and still recovers both misspellings and intent.
