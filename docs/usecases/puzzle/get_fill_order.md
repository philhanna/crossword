[PuzzleUseCases](README.md) · `get_fill_order`

### UC-030: Suggest What to Fill Next
- **Goal:** Find the slots that are the best candidates to fill next.
- **Preconditions:** The puzzle exists and a word list is configured.
- **Main Flow:**
  1. Constructor asks for the fill order (`GET /api/puzzles/{name}/fill-order`).
  2. System returns the cached ranking if it has one for this puzzle.
  3. Otherwise System loads the puzzle and ranks its open slots by how constrained they are.
  4. System caches and returns up to `top_n` rows (default 10), each with number, direction, pattern, candidate count, critical flag and reason.
- **Success Outcome:** A ranked list is returned. The puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 3:** System returns 404.
  - **A2 — A different `top_n` is asked for while a result is cached at step 2:** The cached list is returned as it is; `top_n` is not part of the cache key.
  - **A3 — The puzzle was replaced by `copy_puzzle` since the ranking was cached at step 2:** The old ranking is returned, because saving under a name does not clear its cache.
