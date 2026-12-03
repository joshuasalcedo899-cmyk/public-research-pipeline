"""Exit nonzero for missing, failed, or stale runs; cron/systemd can notify."""
import argparse, json, sys
from pathlib import Path
from datetime import datetime, timezone
p=argparse.ArgumentParser(); p.add_argument('file'); p.add_argument('--max-age-hours',type=float,default=26); a=p.parse_args()
try:
    report=json.loads(Path(a.file).read_text()); age=(datetime.now(timezone.utc)-datetime.fromisoformat(report['finished_at'])).total_seconds()/3600
    if report['status']!='ok' or not 0 <= age <= a.max_age_hours: raise ValueError(f'unhealthy or stale: {report["status"]}, {age:.1f}h')
    print('Healthy')
except Exception as exc:
    print(f'ALERT: {exc}',file=sys.stderr); sys.exit(1)
