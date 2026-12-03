import csv, json
from unittest.mock import Mock
import pytest, requests
from pipeline.core import Client, Record, dedupe, export
from pipeline.sources import hackernews, rss, books, parse_books, parse_rss

def test_hn_dedup_and_tags():
    rows=dedupe(hackernews(None,10,True)); assert len(rows)==2
    assert {'ai','python','pricing','security'} <= set(rows[0].tags)
    assert '<p>' not in rows[0].text

def test_rss_and_dates():
    rows=rss(None,10,True); assert len(rows)==2
    assert rows[0].published_at=='2026-12-02T12:00:00+00:00'
    assert rows[0].text==''

def test_atom():
    rows=parse_rss('<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>News</title><id>1</id><link href="https://example.org/a"/><updated>2026-01-01T00:00:00Z</updated></entry></feed>')
    assert rows[0].external_id=='1'

def test_book_pagination():
    rows=books(None,2,True); assert len(rows)==2
    assert rows[1].url=='https://books.toscrape.com/catalogue/demo-book_2/index.html'
    assert rows[0].metadata['price_gbp']=='19.99'

def test_layout_change():
    with pytest.raises(ValueError,match='layout'): parse_books('<html/>','https://books.toscrape.com/')

def test_retry_after():
    session=Mock(); a=Mock(status_code=429,headers={'Retry-After':'3'}); b=Mock(status_code=200,headers={}); session.get.side_effect=[a,b]
    sleep=Mock(); client=Client(session=session,sleep=sleep)
    assert client.get('https://example.org') is b; sleep.assert_any_call(3.0)

def test_long_retry_defers():
    session=Mock(); session.get.return_value=Mock(status_code=429,headers={'Retry-After':'3600'})
    with pytest.raises(RuntimeError,match='long wait'): Client(session=session,sleep=lambda _:None).get('https://example.org')

def test_exports(tmp_path):
    r=Record('test','1','https://example.org/a#x','=SUM(1,2)')
    export([r],tmp_path)
    assert json.loads((tmp_path/'records.json').read_text())[0]['url']=='https://example.org/a'
    assert next(csv.DictReader((tmp_path/'records.csv').open()))['title'].startswith("'=")

def test_dedupe_source_scope():
    a=Record('a','1','https://example.org/a','A'); b=Record('b','1','https://example.org/b','B')
    assert len(dedupe([a,a,b]))==2
