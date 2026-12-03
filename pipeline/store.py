from dataclasses import asdict
from pathlib import Path

def upsert(records, dsn):
    import psycopg
    from psycopg.types.json import Jsonb
    sql = '''INSERT INTO research_records (source, external_id, url, title, body, published_at, collected_at, tags, metadata)
    VALUES (%(source)s, %(external_id)s, %(url)s, %(title)s, %(text)s, %(published_at)s, %(collected_at)s, %(tags)s, %(metadata)s)
    ON CONFLICT (source, external_id) DO UPDATE SET url=EXCLUDED.url, title=EXCLUDED.title, body=EXCLUDED.body,
    published_at=EXCLUDED.published_at, collected_at=EXCLUDED.collected_at, tags=EXCLUDED.tags, metadata=EXCLUDED.metadata'''
    rows = []
    for record in records:
        row = asdict(record); row['tags'] = Jsonb(row['tags']); row['metadata'] = Jsonb(row['metadata']); rows.append(row)
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(Path(__file__).with_name('schema.sql').read_text())
        cur.executemany(sql, rows)
