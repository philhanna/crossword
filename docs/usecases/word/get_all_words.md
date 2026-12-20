[WordUseCases](README.md) · `get_all_words`

### UC-034: List the Whole Dictionary
- **Goal:** Get every word in the loaded word list.
- **Preconditions:** A word list is loaded.
- **Main Flow:**
  1. Calling code asks for all words.
  2. System reads them from the word list.
  3. System returns them in lower case, sorted.
- **Success Outcome:** The full list is returned. Nothing is changed. No HTTP route or tool currently calls this method.
- **Alternate Flows:**
  - **A1 — No words loaded at step 2:** System returns an empty list.
