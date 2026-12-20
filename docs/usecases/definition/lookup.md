[DefinitionUseCases](README.md) · `lookup`

### UC-056: Look Up a Word's Definitions
- **Goal:** Read dictionary definitions of a word while choosing answers or writing clues.
- **Preconditions:** A definition provider is configured (`definition_provider`, default `wiktionary`) and can be reached over the network.
- **Main Flow:**
  1. Constructor asks for definitions (`GET /api/words/{word}/definitions`).
  2. System queries the provider.
  3. System groups the definitions, with examples, by part of speech.
  4. System returns `word` and `entries`.
- **Success Outcome:** The definitions are shown. Nothing is stored.
- **Alternate Flows:**
  - **A1 — Word not found at step 2:** System returns 404 "No definitions found".
  - **A2 — Provider returns another error or cannot be reached at step 2:** System returns 500.
