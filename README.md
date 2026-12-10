# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
See `ISSUE.md` for the original assignment and `NOTES.md` for the changes.

## Run the API

No runtime dependencies are needed. From the project root:

```sh
python -m jobfeed.api
```

Open <http://127.0.0.1:8000/jobs?city=Pune&q=analyst>.

`GET /jobs` returns a JSON array of unique fresher jobs, newest first.
Optional query parameters:

- `city`: case-insensitive city name, including aliases such as Bangalore.
- `q`: case-insensitive substring of the job title.
- `fresher_only`: `true` (default) or `false` to include experienced roles.

Cities are normalized in the response. Duplicate posts use company, title, and
city as their identity, preserving the first occurrence. Dates use YYYY-MM-DD.
Invalid `fresher_only` values return 400; unknown paths return 404.

Use `--port 8080` to change the port or `--data path/to/jobs.json` for another
dataset. Data is loaded at startup; restart after changing it. This small
standard-library server is intended for local demonstration.

## Run tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
