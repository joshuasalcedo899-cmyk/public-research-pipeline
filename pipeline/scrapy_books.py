"""Optional Scrapy implementation of the same permitted sandbox adapter."""
import scrapy
from dataclasses import asdict
from urllib.parse import urlsplit
from pipeline.sources import BOOKS, parse_books
from pipeline.core import AGENT

class BooksSpider(scrapy.Spider):
    name = 'books_demo'
    allowed_domains = ['books.toscrape.com']
    start_urls = [BOOKS]
    custom_settings = {'ROBOTSTXT_OBEY': True, 'USER_AGENT': AGENT, 'DOWNLOAD_DELAY': 1.0,
                       'CONCURRENT_REQUESTS_PER_DOMAIN': 1, 'AUTOTHROTTLE_ENABLED': True,
                       'RETRY_TIMES': 2, 'DOWNLOAD_TIMEOUT': 20, 'REDIRECT_ENABLED': False,
                       'RETRY_HTTP_CODES': [500,502,503,504,408], 'FEED_EXPORT_ENCODING':'utf-8'}
    def __init__(self, pages=2, *args, **kwargs):
        super().__init__(*args, **kwargs); self.pages=int(pages); self.count=0
        if not 1 <= self.pages <= 5: raise ValueError('pages 1–5')
    def parse(self, response):
        self.count += 1
        records, next_url = parse_books(response.text, response.url)
        for record in records: yield asdict(record)
        if next_url and self.count < self.pages and urlsplit(next_url).scheme == 'https' and urlsplit(next_url).netloc == 'books.toscrape.com':
            yield response.follow(next_url, callback=self.parse)
