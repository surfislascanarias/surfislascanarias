#!/usr/bin/env python3
"""Measure the live website using Google's mobile PageSpeed Insights API."""
import os,json
from urllib.parse import urlencode
from urllib.request import urlopen
params=[('url','https://www.surfislascanarias.com/'),('strategy','mobile'),('category','performance'),('category','seo'),('category','accessibility')]
if os.getenv('PAGESPEED_API_KEY'):params.append(('key',os.environ['PAGESPEED_API_KEY']))
try:
    with urlopen('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'+urlencode(params),timeout=120) as response:
        data=json.load(response)
    result=data['lighthouseResult']
    lines=['## PageSpeed móvil · dominio público']
    for name in ('performance','seo','accessibility'):
        lines.append(f"- {name}: {round(result['categories'][name]['score']*100)}/100")
    for name in ('largest-contentful-paint','cumulative-layout-shift','total-blocking-time','first-contentful-paint'):
        lines.append(f"- {name}: {result['audits'][name]['displayValue']}")
    report='\n'.join(lines)+'\n'
    print(report)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write(report)
except Exception as exc:
    # Never print a request URL containing a secret.
    print(f'::warning::PageSpeed audit unavailable ({type(exc).__name__}); configure PAGESPEED_API_KEY if quota is exhausted.')
