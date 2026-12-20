[DefinitionUseCases](README.md) · `lookup`

### UC-056: Look Up a Word's Definitions
- **Goal:** Read dictionary definitions of a word while choosing answers or writing clues.
- **Preconditions:** A definition provider is configured (`definition_provider`, default `wiktionary`) and can be reached over the network.
- **Main Flow:**
  1. Constructor asks for definitions (`GET /api/words/{word}/definitions`).
  2. System queries the provider and, if `wikipedia_summary` is `on` (the default), Wikipedia.
  3. System groups the definitions, with examples, by part of speech.
  4. System returns `word`, `entries`, `summary` and `definitions_failed`.
- **Success Outcome:** The definitions are shown. Nothing is stored.
- **Alternate Flows:**
  - **A1 — Neither source has the word at step 2:** System returns 404 "No definitions found".
  - **A2 — Provider fails at step 2:** System returns the summary with `definitions_failed` set, or 500 if there is no summary.
  - **A3 — Wikipedia fails, or has no single article, at step 2:** System returns the definitions with no summary.
