import argparse, logging, os, sys
from pathlib import Path
from .core import Client, atomic_json, dedupe, export, now
from .sources import hackernews, rss, books
from .store import upsert

def main():
    p = argparse.ArgumentParser(description='Public-source research portfolio pipeline')
    p.add_argument('--source', choices=['all','hn','rss','books'], default='all')
    p.add_argument('--offline', action='store_true', help='Use synthetic fixtures, never network')
    p.add_argument('--out', default='output'); p.add_argument('--limit', type=int, default=10)
    p.add_argument('--pages', type=int, default=2)
    args = p.parse_args()
    if not 1 <= args.limit <= 100 or not 1 <= args.pages <= 5: p.error('limit 1–100; pages 1–5')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    out = Path(args.out); report = {'started_at': now(), 'mode': 'fixture' if args.offline else 'live', 'sources': {}}
    client = Client(); records = []; failed = False
    jobs = {'hn': (hackernews,args.limit), 'rss': (rss,args.limit), 'books': (books,args.pages)}
    try:
        for name,(fn,n) in jobs.items():
            if args.source not in ('all', name): continue
            try:
                batch = fn(client,n,args.offline)
                if not batch: raise ValueError('Zero records; investigate source')
                records.extend(batch); report['sources'][name] = {'status':'ok','records':len(batch)}
            except Exception as exc:
                logging.exception('Source %s failed',name); failed = True
                report['sources'][name] = {'status':'failed','error':str(exc)}
        records = dedupe(records)
        if not failed:
            if os.getenv('DATABASE_URL') and not args.offline: upsert(records, os.environ['DATABASE_URL'])
            export(records,out)
        report['records'] = len(records)
    except Exception as exc:
        logging.exception('Storage or export failed'); failed=True; report['error']=str(exc)
    finally:
        client.close(); report['status']='failed' if failed else 'ok'; report['finished_at']=now()
        atomic_json(out/'health.json',report)
    logging.info('Run %s (%d unique records)',report['status'],len(records))
    return int(failed)

if __name__ == '__main__': sys.exit(main())
