Fixed experience parsing to take the lowest number in a range.
Made city alias lookup case-insensitive.
Deduplication now ignores case and surrounding whitespace and normalizes city aliases.
Duplicate identity remains company + title + city; URL tracking parameters do not affect it.
Added search with city aliases, case-insensitive title matching, and optional fresher filtering.
Search returns new dictionaries sorted by posting date, newest first.
Added a local standard-library HTTP API with JSON responses and query validation.
Chose the backend track; no frontend or deployment was added.
Kept the original tests unchanged and added search/API regression tests.
No existing functionality or files were discarded.
