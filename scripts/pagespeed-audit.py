#!/usr/bin/env python3
"""Measure the live website without exposing API credentials."""
import os,json
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlencode
from urllib.request import urlopen
categories=('performance','accessibility','best-practices','seo')
metrics=('largest-contentful-paint','cumulative-layout-shift','total-blocking-time','first-contentful-paint','speed-index')
report={'url':'https://www.surfislascanarias.com/','checked_at':datetime.now(timezone.utc).isoformat(),'results':{}}
lines=['## PageSpeed Insights · dominio público']
for strategy in ('mobile','desktop'):
    params=[('url',report['url']),('strategy',strategy)]+[('category',c) for c in categories]
    if os.getenv('PAGESPEED_API_KEY'):params.append(('key',os.environ['PAGESPEED_API_KEY']))
    try:
        with urlopen('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'+urlencode(params),timeout=120) as response:
            data=json.load(response)
        result=data['lighthouseResult']
        scores={c:round(result['categories'][c]['score']*100) for c in categories}
        measured={m:{'value':result['audits'][m]['numericValue'],'display':result['audits'][m]['displayValue']} for m in metrics}
        report['results'][strategy]={'scores':scores,'metrics':measured,'field_data':data.get('loadingExperience',{}).get('overall_category','not available')}
        lines += ['',f'### {strategy}']+[f'- {c}: {v}/100' for c,v in scores.items()]+[f'- {m}: {v["display"]}' for m,v in measured.items()]
    except Exception as exc:
        # Never print a request URL containing a secret.
        report['results'][strategy]={'error':type(exc).__name__}
        lines.append(f'- {strategy}: no disponible ({type(exc).__name__})')
        print(f'::warning::PageSpeed {strategy} audit unavailable ({type(exc).__name__}).')
Path('pagespeed-report.json').write_text(json.dumps(report,indent=2)+'\n')
summary='\n'.join(lines)+'\n'
print(summary)
if os.getenv('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write(summary)
