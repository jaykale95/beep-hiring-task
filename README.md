# Job Feed Starter — Backend Track

A small Python fresher job feed and JSON API.

## Run tests
```bash
python -m pip install pytest
pytest -q
```

## Run API
From this directory:
```bash
python -m jobfeed.api
```
Then request `http://localhost:8000/jobs?city=Pune&q=analyst`.
The endpoint returns JSON sorted newest-first. Fresher-only is the default;
pass `fresher_only=false` to include all experience levels.

No runtime dependencies are required (Python standard library only).
