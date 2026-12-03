"""Shared normalization, bounded HTTP retries, export, and health utilities."""
import csv, json, logging, re, time, os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import requests
from bs4 import BeautifulSoup

LOG = logging.getLogger(__name__)
AGENT = 'PublicResearchPortfolio/1.0 (educational demonstration)'

def now():
    return datetime.now(timezone.utc).isoformat()

def clean(value):
    return ' '.join(BeautifulSoup(str(value or ''), 'html.parser').get_text(' ', strip=True).split())

def tags(text):
    rules = {'ai': r'\b(ai|llm|machine learning)\b', 'python': r'\bpython\b',
             'pricing': r'\b(price|pricing|cost|expensive|cheap)\b',
             'quality': r'\b(quality|bug|broken|reliable|review)\b',
             'security': r'\b(security|privacy|vulnerability)\b'}
    return [k for k, p in rules.items() if re.search(p, text, re.I)]

def canonical(url):
    u = urlsplit(url)
    if u.scheme not in ('http', 'https') or not u.hostname:
        raise ValueError(f'Invalid HTTP URL: {url}')
    return urlunsplit((u.scheme.lower(), u.netloc.lower(), u.path or '/', u.query, ''))

@dataclass
class Record:
    source: str
    external_id: str
    url: str
    title: str
    text: str = ''
    published_at: str | None = None
    collected_at: str = ''
    tags: list | None = None
    metadata: dict | None = None

    def __post_init__(self):
        self.url = canonical(self.url)
        self.title, self.text = clean(self.title), clean(self.text)
        if not self.external_id or not self.title:
            raise ValueError('Missing record ID or title')
        self.collected_at = self.collected_at or now()
        self.tags = tags(self.title + ' ' + self.text) if self.tags is None else self.tags
        self.metadata = self.metadata or {}

class Client:
    def __init__(self, delay=1.0, attempts=4, session=None, sleep=time.sleep):
        self.session = session or requests.Session()
        self.session.headers.update({'User-Agent': AGENT})
        self.delay, self.attempts, self.sleep = delay, attempts, sleep

    def get(self, url):
        for attempt in range(self.attempts):
            self.sleep(self.delay)
            try:
                response = self.session.get(url, timeout=(5, 20), allow_redirects=False)
            except (requests.Timeout, requests.ConnectionError):
                if attempt + 1 == self.attempts:
                    raise
                self.sleep(2 ** attempt)
                continue
            if response.status_code in (429, 500, 502, 503, 504):
                if attempt + 1 == self.attempts:
                    response.raise_for_status()
                retry = response.headers.get('Retry-After')
                wait = 2 ** attempt
                if retry:
                    try:
                        wait = max(wait, float(retry))
                    except ValueError:
                        try:
                            wait = max(wait, (parsedate_to_datetime(retry) - datetime.now(timezone.utc)).total_seconds())
                        except (ValueError, TypeError, OverflowError):
                            pass
                if wait > 120:
                    raise RuntimeError('Server requested a long wait; defer to next scheduled run')
                LOG.warning('HTTP %s; retry in %.1fs', response.status_code, wait)
                self.sleep(wait)
                continue
            if 300 <= response.status_code < 400:
                raise RuntimeError('Unexpected redirect; review destination and policy before updating URL')
            response.raise_for_status()
            return response
        raise RuntimeError('Retry loop exhausted')

    def close(self):
        self.session.close()

def dedupe(records):
    return list({(r.source, r.external_id): r for r in records}.values())

def atomic_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    os.replace(tmp, path)

def export(records, folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    rows = [asdict(r) for r in records]
    atomic_json(folder / 'records.json', rows)
    tmp = folder / 'records.csv.tmp'
    with tmp.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(Record.__dataclass_fields__))
        writer.writeheader()
        for row in rows:
            row = dict(row)
            for name in ('tags', 'metadata'):
                row[name] = json.dumps(row[name], ensure_ascii=False)
            # Protect spreadsheet users from formula injection in untrusted text.
            for name, value in row.items():
                if isinstance(value, str) and value.startswith(('=', '+', '-', '@', '\t', '\r', '\n')):
                    row[name] = "'" + value
            writer.writerow(row)
    os.replace(tmp, folder / 'records.csv')
