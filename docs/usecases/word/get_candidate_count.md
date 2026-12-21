[WordUseCases](README.md) · `get_candidate_count`

### UC-037: Count the Words That Fit a Slot
- **Goal:** Measure how constrained a slot is.
- **Preconditions:** The word belongs to a loaded puzzle. An optional cache may be shared between calls.
- **Main Flow:**
  1. Calling code (the fill-order ranking) passes a word.
  2. System works out the crossing constraints.
  3. System finds the matching words and removes duplicates and words below the minimum score (unless that would leave none).
  4. System returns the count.
- **Success Outcome:** A number is returned. The puzzle is not changed; the cache, if given, is filled.
- **Alternate Flows:**
  - **A1 — Same pattern, length and excluded words already cached at step 3:** System returns the cached count.
