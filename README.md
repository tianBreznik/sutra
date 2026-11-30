# December calendar

Static site (haveagood.today-style pager) for 1–25 December, one silhouette per day.

## Local preview

```bash
python3 -m http.server 8765 --bind 0.0.0.0
```

Open http://127.0.0.1:8765/

## Regenerate images

```bash
python3 -m venv .venv
.venv/bin/pip install Pillow
.venv/bin/python3 scripts/extract_positions.py
```

## GitHub Pages

After the repo is on GitHub, enable **Settings → Pages → Build and deployment → GitHub Actions**. Pushes to `main` publish the site.