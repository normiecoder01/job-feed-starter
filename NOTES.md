1. **What broke:** `normalize_city` and `dedupe` failed on case-sensitive and whitespace inputs.
2. **What broke:** `min_years` checked the last number (`nums[-1]`), and `"intern" in e` matched inside `"internal"` as `0` exp.
3. **What I changed:** Improved normalization with case-folding and `" ".join(...split())` to collapse inner whitespace (plus `.strip(".,;")`).
4. **What I changed:** Changed `nums[-1]` to `min(int(n) for n in nums)` to get the minimum experience years.
5. **What I changed:** Replaced `"intern" in e` with word-boundary regex to match whole words, not substrings.
6. **What I changed:** Built a FastAPI backend with `search(...)` and `GET /jobs` sorted newest first.
7. **What I changed:** Built the mobile-first `Pehla Kadam` frontend.
8. **Enhancements:** Added input validation, UTF-8 `load`, and graceful exception handling in feed methods.
9. **Enhancements:** Added backend fuzzy search, decoupled `JobRepository`, and sanitized HTTP error codes; added 300ms debouncing and frontend pagination (kept off backend to preserve the expected URL contract).
10. **What I threw away:** Commented out the original buggy feed implementations; nothing else was discarded.
