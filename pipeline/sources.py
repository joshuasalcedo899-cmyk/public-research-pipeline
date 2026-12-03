"""Three small, independent source adapters; fixtures make them reproducible offline."""
import hashlib, json, re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
from .core import AGENT, Record

FIX = Path(__file__).resolve().parent.parent / 'fixtures'
HN = 'https://hacker-news.firebaseio.com/v0/'
RSS = 'https://blog.python.org/rss.xml'
BOOKS = 'https://books.toscrape.com/'

def parse_hn(item):
    if not item or item.get('dead') or item.get('deleted') or item.get('type') != 'story':
        return None
    return Record('hackernews', str(item['id']), f'https://news.ycombinator.com/item?id={item["id"]}',
                  item['title'], item.get('text', ''), datetime.fromtimestamp(item['time'], timezone.utc).isoformat(),
                  metadata={'score': item.get('score', 0), 'comment_count': item.get('descendants', 0)})

def hackernews(client, limit, offline=False):
    items = json.loads((FIX/'hn.json').read_text()) if offline else [client.get(f'{HN}item/{i}.json').json() for i in client.get(HN+'topstories.json').json()[:limit]]
    return [r for item in items[:limit] if (r := parse_hn(item)) is not None]

def date_iso(value):
    if not value: return None
    try:
        dt = parsedate_to_datetime(value)
    except (ValueError, TypeError):
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return dt.replace(tzinfo=dt.tzinfo or timezone.utc).astimezone(timezone.utc).isoformat()

def parse_rss(xml):
    root = ET.fromstring(xml)
    out = []
    atom = '{http://www.w3.org/2005/Atom}'
    for item in root.findall('./channel/item') + root.findall(atom+'entry'):
        if item.tag == atom+'entry':
            link = next((x.get('href') for x in item.findall(atom+'link') if x.get('rel', 'alternate') == 'alternate'), None)
            title = item.findtext(atom+'title'); summary = item.findtext(atom+'summary') or item.findtext(atom+'content')
            published = item.findtext(atom+'published') or item.findtext(atom+'updated'); guid = item.findtext(atom+'id')
        else:
            link = item.findtext('link'); title = item.findtext('title'); summary = item.findtext('description')
            published = item.findtext('pubDate'); guid = item.findtext('guid')
        if not link or not title:
            raise ValueError('Feed entry lacks a link or title')
        # Store headlines and metadata, not full articles or feed bodies.
        out.append(Record('python_rss', guid or hashlib.sha256(link.encode()).hexdigest(), link, title, '', date_iso(published)))
    return out

def rss(client, limit, offline=False):
    return parse_rss((FIX/'rss.xml').read_bytes() if offline else client.get(RSS).content)[:limit]

def parse_books(html, url):
    soup = BeautifulSoup(html, 'html.parser'); out = []
    cards = soup.select('article.product_pod')
    if not cards: raise ValueError('No product cards: possible layout change')
    for card in cards:
        link = card.select_one('h3 a'); price = card.select_one('.price_color'); rating = card.select_one('.star-rating')
        if not link or not price or not rating or not link.get('href') or not link.get('title'):
            raise ValueError('Missing required product field: layout may have changed')
        target = urljoin(url, link['href']); amount = re.search(r'\d+\.\d{2}', price.get_text())
        if not amount: raise ValueError('Unexpected price format')
        rating_value = next((x for x in rating.get('class', []) if x in ('One','Two','Three','Four','Five')), None)
        if not rating_value: raise ValueError('Unexpected rating format')
        out.append(Record('books_demo', target, target, link['title'], metadata={'price_gbp': amount.group(), 'rating': rating_value, 'synthetic_catalog': True}))
    next_link = soup.select_one('li.next a')
    return out, urljoin(url, next_link['href']) if next_link else None

def books(client, pages, offline=False):
    url = BOOKS; out = []; visited = set()
    if not offline:
        robots = RobotFileParser(); robots.set_url(urljoin(BOOKS, 'robots.txt'))
        # Sandbox permission is explicit; only a missing robots file is treated as absent.
        import requests
        try: robots.parse(client.get(robots.url).text.splitlines())
        except requests.HTTPError as e:
            if e.response.status_code != 404: raise
            robots.parse(['User-agent: *', 'Disallow:'])
    for i in range(1, pages+1):
        if not url: break
        if url in visited or urlsplit(url).netloc != urlsplit(BOOKS).netloc or urlsplit(url).scheme != 'https':
            raise ValueError('Pagination loop or unexpected destination')
        visited.add(url)
        if not offline:
            if not robots.can_fetch(AGENT, url): raise PermissionError(f'Robots disallows {url}')
            delay = robots.crawl_delay(AGENT) or robots.crawl_delay('*')
            if delay: client.delay = max(client.delay, delay)
            html = client.get(url).text
        else:
            html = (FIX/f'books{i}.html').read_text(encoding='utf-8')
        records, url = parse_books(html, url); out.extend(records)
    return out
