# Personal Website

A small static personal website, built by one Python script and deployed to GitHub Pages
at **[maxdavy.com](https://maxdavy.com/)**. Its look is borrowed from
[potato.cheap](https://potato.cheap).

The old address, `daxmavy.github.io`, now serves only a redirect stub (see the
`daxmavy/daxmavy.github.io` repository).

## Local development

You need [uv](https://docs.astral.sh/uv/).

```bash
uv run build.py                              # writes the site to ./dist
python3 -m http.server --directory dist      # http://localhost:8000
uv run --with pytest --with markdown --with pyyaml pytest tests
```

## Where things are

- **Home page, with research and bio**: the `HOME` text in `build.py`.
- **Blog posts**: `content/blog/posts/<slug>.md`. A post with `draft: true` is not published.
- **Tips**: `content/tips/<slug>/index.md`. A tip with a `gdoc:` line is refreshed from
  that Google Doc on every deploy (`scripts/sync_gdoc.py`).
- **Standalone pages**: `content/<name>/index.md`, listed in `PAGES` in `build.py`.
- **Design**: `static/style.css`. Everything in `static/` is copied to the site as is.
- **Newsletter form**: `SUBSCRIBE` in `build.py` (Buttondown).

Posts are Markdown with footnotes (`[^1]`).

## Deployment

The site automatically deploys to GitHub Pages when you push to the `main` branch.

### How the custom domain is wired

- `static/CNAME` claims `maxdavy.com` for this repository.
- Pages source is set to **GitHub Actions**; `.github/workflows/deploy.yml` builds
  with `build.py` and deploys on every push to `main`.
- DNS lives in Cloudflare: apex `A`/`AAAA` records for `maxdavy.com` point at the
  GitHub Pages anycast addresses, and `www` is a `CNAME` to `daxmavy.github.io`.
  Manage them with `~/.claude/skills/maxdavy-site/scripts/maxdavy.sh dns list`.

