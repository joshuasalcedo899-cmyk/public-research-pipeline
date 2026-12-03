# Application guide

## Copy-ready application (confirm rate/hours and replace placeholders)

PIPELINE

Hi,

I'm interested in your part-time Python scraping and data pipeline developer role. Your focus on reliable public-source research, clean structured data, and maintainable automated jobs is exactly the kind of work I'd like to contribute to.

I have prepared an AI-assisted demonstration portfolio tailored to your requirements:

1. Hacker News community discussion collector — official API ingestion, normalization, retry handling, and keyword tagging.
2. RSS/news monitor — RSS and Atom parsing, stable IDs, UTC timestamps, and structured headline exports.
3. Books to Scrape catalog scraper — BeautifulSoup pagination, robots checks, layout validation, and a separate Scrapy example.

Code and setup notes: [YOUR GITHUB REPOSITORY URL]

The shared pipeline includes deduplication, JSON/CSV export, a PostgreSQL upsert implementation, health reports, and a sample Linux cron schedule. The offline demonstration has nine passing automated tests. The live integrations still need validation. These are portfolio prototypes, not past client projects.

Rate: $10 USD/hour (negotiable depending on scope).
Availability: 20 hours per week, Monday to Friday.
US Eastern overlap: 8 AM–12 PM EST / 9 AM–1 PM EDT (9 PM–1 AM Philippine time).
Python experience: [ADD YOUR ACTUAL EXPERIENCE; DO NOT INVENT YEARS].

I'm happy to walk through the code and complete a small paid trial task to demonstrate my current abilities. I would use free/open-source tools first and request approval before adding paid APIs or services.

Thank you for considering my application.

[YOUR NAME]

## Publish your code samples

1. Create a GitHub account or sign in at https://github.com/.
2. Create a new public repository named `public-research-pipeline`. If using the commands below, do not initialize it with a README.
3. Unzip the package. In a terminal inside the `pipeline_portfolio` folder, run:

```bash
git init
git add .
git commit -m "Add public research pipeline demonstration"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/public-research-pipeline.git
git push -u origin main
```

Replace YOUR_USERNAME and authenticate through GitHub. Alternatively, use GitHub's file upload UI and preserve the folders. Check that the README, code, tests, fixtures and sample output are visible. Review the contents and remove this application guide before uploading if you want to keep your rate and application private. Never upload database passwords or other secrets.

## Interview prep — be able to explain in your own words

- **What is a scraper?** It extracts structured data from approved web sources. Prefer official APIs or RSS where available and use HTML scraping only when permitted.
- **How do you handle rate limits?** Use request delays, limited concurrency, bounded retries and exponential backoff. Honor Retry-After; stop or defer when the service requests a long delay.
- **How do you handle layout changes?** Detect missing required selectors, fail instead of silently publishing malformed data, log errors and add fixture-based regression tests.
- **How do you deduplicate?** Use a stable `(source, external_id)` key in memory and as a PostgreSQL primary key. Upsert repeated records; cross-source duplicates need additional canonicalization or matching.
- **How do you automate jobs?** Cron or systemd timers with a lock, logging, nonzero exit status, freshness checking and a configured notification channel.
- **What does robots.txt mean?** It is a crawling instruction, not a substitute for terms or permission. Do not bypass authentication or blocks. APIs have their own rules.
- **How do you use Playwright?** It controls a browser and waits for dynamic content. The provided local example waits for an article inserted with JavaScript. Prefer lightweight HTTP clients when possible.
- **How do you use Postgres?** The implementation creates a table with source/ID primary key and parameterized upserts; JSONB holds tags and metadata. Test a real database before claiming mastery.
- **What would you build first for the employer?** Agree on sources, legal access, expected volume and fields; start with one approved source and tests, then add monitoring and incremental collection.

## Before sending

- Confirm your real Python experience and availability. A strict two-year requirement may mean this role is not a fit yet if you are a beginner; do not imply professional experience you do not have.
- Install Python and Git, run the offline demo and tests yourself, inspect the JSON/CSV, and be able to modify a tag rule or fix a selector.
- Verify optional integrations in your own environment if you intend to claim hands-on experience with them.
- Replace placeholders and check that the repository link works in a signed-out browser.
