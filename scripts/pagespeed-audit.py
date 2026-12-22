#!/usr/bin/env python3
"""Measure the live website without exposing API credentials."""
import os,json,subprocess,tempfile
from urllib.error import HTTPError
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlencode
from urllib.request import urlopen
categories=('performance','accessibility','best-practices','seo')
metrics=('largest-contentful-paint','cumulative-layout-shift','total-blocking-time','first-contentful-paint','speed-index')
report={'url':'https://www.surfislascanarias.com/','checked_at':datetime.now(timezone.utc).isoformat(),'results':{}}
lines=['## PageSpeed Insights · dominio público']
def summarize(result,engine,field='not available'):
    scores={c:round(result['categories'][c]['score']*100) for c in categories}
    measured={m:{'value':result['audits'][m]['numericValue'],'display':result['audits'][m]['displayValue']} for m in metrics}
    return {'engine':engine,'scores':scores,'metrics':measured,'field_data':field}
def fallback(strategy):
    # Independent lab measurement using the official Lighthouse CLI, not a Google PSI score.
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'lighthouse.json'
        cmd=['npx','--yes','lighthouse@13.9.0',report['url'],'--only-categories='+','.join(categories),
             '--output=json','--output-path='+str(path),'--quiet','--chrome-flags=--headless']
        if strategy=='desktop':cmd.append('--preset=desktop')
        subprocess.run(cmd,check=True,timeout=180,capture_output=True)
        result=json.loads(path.read_text())
        if result.get('runtimeError'):raise RuntimeError('Lighthouse runtime error')
        return summarize(result,'Lighthouse CLI')
for strategy in ('mobile','desktop'):
    params=[('url',report['url']),('strategy',strategy)]+[('category',c) for c in categories]
    if os.getenv('PAGESPEED_API_KEY'):params.append(('key',os.environ['PAGESPEED_API_KEY']))
    try:
        with urlopen('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'+urlencode(params),timeout=120) as response:
            data=json.load(response)
        result=data['lighthouseResult']
        entry=summarize(result,'Google PageSpeed Insights API',data.get('loadingExperience',{}).get('overall_category','not available'))
    except Exception as exc:
        # Never print a request URL or response body containing a secret.
        reason=f'HTTP {exc.code}' if isinstance(exc,HTTPError) else type(exc).__name__
        print(f'::warning::PageSpeed {strategy} API unavailable ({reason}); running Lighthouse CLI.')
        try:
            entry=fallback(strategy)
            entry['api_error']=reason
        except Exception as lab_exc:
            entry={'error':reason,'lab_error':type(lab_exc).__name__}
    report['results'][strategy]=entry
    if 'scores' in entry:
        lines += ['',f'### {strategy} · {entry["engine"]}']+[f'- {c}: {v}/100' for c,v in entry['scores'].items()]+[f'- {m}: {v["display"]}' for m,v in entry['metrics'].items()]
    else:
        lines.append(f'- {strategy}: no disponible ({entry["error"]}; {entry["lab_error"]})')
Path('pagespeed-report.json').write_text(json.dumps(report,indent=2)+'\n')
summary='\n'.join(lines)+'\n'
print(summary)
if os.getenv('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write(summary)
