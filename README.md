# Public Research Pipeline — Portfolio Demonstration

A small, AI-assisted portfolio prototype for a public-source research engineering role. Three adapters feed a common Python normalization, deduplication, tagging, JSON/CSV and optional PostgreSQL pipeline. Not previous client work; not production-proven.

## Projects

| Project | Source | Features | Code |
|---|---|---|---|
| 1. Community discussion collector | Official Hacker News public API | Top stories, story text, score/comment counts, skip deleted items, bounded HTTP retries | `pipeline/sources.py` (`hackernews`, `parse_hn`) |
| 2. News/RSS monitor | Python Insider official RSS | RSS/Atom parsing, stable IDs, UTC timestamps, headline metadata, tagging | `pipeline/sources.py` (`rss`, `parse_rss`) |
| 3. Catalog scraper | Books to Scrape, explicitly designated practice sandbox | BeautifulSoup, pagination, robots check, schema/layout checks; optional Scrapy implementation | `pipeline/sources.py` (`books`, `parse_books`), `pipeline/scrapy_books.py` |

The catalog ratings and prices are fictional, not real reviews or product data. The HN adapter collects story-level metadata, not entire comment trees. Reddit and commercial review sites are deliberately not integrated; verify permissions, API conditions, retention and costs before adding them. The code does not bypass CAPTCHA, access controls or rate limits.

## Quick start (Python 3.10+)

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline --offline --out output
.\.venv\Scripts\python.exe ops/check_health.py output/health.json
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m pipeline --offline --out output
python ops/check_health.py output/health.json
```

For the core offline demo only, install `requests beautifulsoup4 pytest` instead of all dependencies. `--offline` performs no network calls and does not write to Postgres. It reads hand-authored synthetic fixtures and generates six unique records (seven parsed rows before deduplication). See `sample_output/` for the verified demonstration. A fresh run updates timestamps. Do not present fixture records as real collected data.

## Architecture

```text
Official API / RSS / permitted HTML sandbox
       |  bounded HTTP requests / parse + validate
       v
   unified Record schema -> clean -> tag -> dedupe (source, external_id)
       |                    |                       |
       JSON/CSV exports     PostgreSQL upsert       health.json + exit code
                                                      |
                                               scheduled health check
```

## Live usage (after checking source policies)

```bash
python -m pipeline --source hn --limit 10 --out output/hn
python -m pipeline --source rss --limit 10 --out output/rss
python -m pipeline --source books --pages 2 --out output/books
python -m pipeline --out output/all
```

Source documentation: [official HN API](https://github.com/HackerNews/API), [Python Insider RSS announcement](https://blog.python.org/2026/03/the-python-insider-blog-has-moved/), [ToScrape sandbox](https://toscrape.com/). Re-check current terms and robots rules before enabling live collection. Official API/RSS use is distinct from crawling web pages. The default client identifies itself, waits between requests, retries transient errors and honors Retry-After up to 120 seconds (otherwise it fails and defers). It stops on redirects rather than following an unreviewed destination. The books adapter checks robots.txt and crawl-delay. A missing robots.txt is accepted only for the explicitly permitted sandbox; other robots errors fail the run. Use a dedicated descriptive contact agent in production.

## Optional Scrapy and Playwright exercises

```bash
scrapy runspider pipeline/scrapy_books.py -a pages=2 -O books_scrapy.json
python -m playwright install chromium
python -m pipeline.browser_demo
```

Run from the repository root. The Scrapy adapter uses robots enforcement, throttling, limited pages and 5xx retries; a 429 is not retried automatically (the primary requests client handles Retry-After). Inspect Scrapy logs and feed counts; this independent example is not wired into the main health pipeline. The Playwright exercise renders only a local synthetic JavaScript page. It is not a live social scraper and does not evade site protections. Both optional examples require dependencies and have not been runtime-tested in the build environment.

## Optional PostgreSQL (Docker)

Install Docker and Compose, then use a strong password set locally (never commit credentials):

```bash
export POSTGRES_PASSWORD='replace-with-your-own-strong-password'
docker compose up -d --wait
export DATABASE_URL='postgresql://research:YOUR_URL_ENCODED_PASSWORD@localhost:5432/research'
python -m pipeline --source hn --limit 10 --out output/hn
```

On PowerShell, use `$env:POSTGRES_PASSWORD = 'your-password'` and `$env:DATABASE_URL = 'postgresql://...'` instead. URL-encode special characters in the DSN. `pipeline/schema.sql` creates the table and indexes; `pipeline/store.py` uses parameterized SQL with `ON CONFLICT` updates. Verify the table with `docker compose exec postgres psql -U research -d research -c 'SELECT source, count(*) FROM research_records GROUP BY source;'`. The PostgreSQL integration is supplied but not runtime-tested. Offline exports never connect to the database.

## Scheduling and alerts

`ops/crontab.example` illustrates Linux cron, a lock to prevent concurrent runs, logs and a four-hourly freshness check. Replace paths and configure a real mail transport or monitoring service; alerts are not automatically delivered by this repository. `health.json` reports source counts, errors and timestamps; any failed source returns nonzero and preserves previous exported files. Outputs are replaced atomically per file, not as a cross-file/DB transaction. Re-running live collection upserts records by source and ID. File exports are the current successful run, not full historical data. Use separate output directories for concurrent/manual jobs.

## Verification and limitations

- Verified offline: 9 pytest tests passed; six unique records exported; health checker returned Healthy.
- Tests cover parsing, RSS/Atom dates, deduplication, tags, layout changes, pagination, Retry-After and CSV formula injection protection.
- No live-source collection, Docker/PostgreSQL connection, Scrapy crawl, browser execution or cron mail delivery verified here. All need testing before production or claiming proficiency.
- This is a small prototype with keyword-based tags, not sentiment analysis. It does not yet do cross-source fuzzy matching, incremental checkpoints, comment traversal, distributed jobs, or source-specific retention/deletion workflows.
- Avoid collecting unnecessary personal information; respect copyright, source permissions, retention requirements and deletion requests. No paid APIs are required by the demo. Any paid service must be approved before integration.

## GitHub publication

Review and understand the code first, run the offline tests yourself, then create a repository called `public-research-pipeline`. Publish the files with GitHub's upload UI or the commands in `APPLICATION_GUIDE.md`. Keep the disclosure that this is an AI-assisted demonstration. Do not claim prior client work or two years of Python if that is not true.
