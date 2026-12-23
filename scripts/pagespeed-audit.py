#!/usr/bin/env python3
"""Audit the live domain with reproducible lab runs; optional keyed PSI is separate."""
import json
import os
import statistics
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

URL = 'https://www.surfislascanarias.com/'
CATEGORIES = ('performance', 'accessibility', 'best-practices', 'seo')
METRICS = ('largest-contentful-paint', 'cumulative-layout-shift',
           'total-blocking-time', 'first-contentful-paint', 'speed-index')
LIGHTHOUSE = '13.9.0'



def deprecation_details(result):
    """Expose the browser's specific deprecation and source, not a full trace."""
    rows = []
    items = result.get('audits', {}).get('deprecations', {}).get('details', {}).get('items', [])
    for item in items[:10]:
        message = re.sub(r'https?://\S+', '[URL]', str(item.get('value', '')))
        message = ' '.join(message.split())[:300]
        source = item.get('source') or {}
        parsed = urlsplit(source.get('url', '') if isinstance(source, dict) else '')
        host = parsed.hostname or 'unknown'
        # Known public script paths are actionable; never keep query/fragment,
        # full third-party paths, source-map contents, or inline script text.
        if host in ('surfislascanarias.com', 'www.surfislascanarias.com'):
            if parsed.path.startswith('/cdn-cgi/'):
                host += '/cdn-cgi/…'
            elif re.fullmatch(r'/assets/js/[a-zA-Z0-9._-]+', parsed.path):
                host += parsed.path
        rows.append({'message': message, 'source': host})
    return rows


def summarize(result, engine):
    scores = {
        category: round(result['categories'][category]['score'] * 100)
        for category in CATEGORIES
    }
    measured = {metric: {'value': result['audits'][metric]['numericValue'],
                         'display': result['audits'][metric]['displayValue']}
                for metric in METRICS}
    # IDs, titles and scores only: never copy request headers, response bodies,
    # full Lighthouse opportunity details, or credential-bearing URLs.
    failures = {}
    for category in CATEGORIES:
        refs = result['categories'][category].get('auditRefs', [])
        items = []
        for ref in refs:
            if not ref.get('weight'):
                continue
            audit = result.get('audits', {}).get(ref['id'], {})
            score = audit.get('score')
            if isinstance(score, (int, float)) and score < 1:
                items.append({'id': ref['id'], 'score': round(score * 100),
                              'weight': ref['weight']})
        failures[category] = sorted(items, key=lambda a: a['score'])[:12]
    return {'engine': engine, 'lighthouse_version': result.get('lighthouseVersion'),
            'scores': scores, 'metrics': measured, 'failing_audits': failures,
            'deprecations': deprecation_details(result)}


def laboratory(strategy):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'lighthouse.json'
        cmd = ['npx', '--yes', 'lighthouse@' + LIGHTHOUSE, URL,
               '--only-categories=' + ','.join(CATEGORIES),
               '--throttling-method=simulate', '--output=json',
               '--output-path=' + str(path), '--quiet',
               '--chrome-flags=--headless']
        if strategy == 'desktop':
            cmd.append('--preset=desktop')
        subprocess.run(cmd, check=True, timeout=180, capture_output=True)
        result = json.loads(path.read_text())
        if result.get('runtimeError'):
            raise RuntimeError('Lighthouse runtime error')
        return summarize(result, 'Lighthouse CLI (independent lab)')


def google(strategy, key):
    params = [('url', URL), ('strategy', strategy), ('key', key)]
    params.extend(('category', category) for category in CATEGORIES)
    with urlopen('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'
                 + urlencode(params), timeout=120) as response:
        payload = json.load(response)
    entry = summarize(payload['lighthouseResult'], 'Google PageSpeed Insights API')
    entry['field_data'] = payload.get('loadingExperience', {}).get(
        'overall_category', 'not available')
    return entry


def reason(exc):
    return f'HTTP {exc.code}' if isinstance(exc, HTTPError) else type(exc).__name__


def aggregate(samples):
    """Report a representative median performance run, not the best score."""
    ordered = sorted(samples, key=lambda x: x['scores']['performance'])
    representative = ordered[len(ordered) // 2]
    return {'representative': representative,
            'median_scores': {c: statistics.median(s['scores'][c] for s in samples)
                              for c in CATEGORIES},
            'sample_scores': [s['scores'] for s in samples],
            'sample_metrics': [s['metrics'] for s in samples],
            'performance_range': [ordered[0]['scores']['performance'],
                                  ordered[-1]['scores']['performance']]}


def sample_count(strategy):
    return max(1, min(3, int(os.getenv('SIC_' + strategy.upper() + '_SAMPLES', '3'))))


def main():
    report = {'url': URL, 'checked_at': datetime.now(timezone.utc).isoformat(),
              'results': {}, 'api_policy': 'keyed and daily only; stop on HTTP 429',
              'lab_policy': 'fresh sequential simulated runs; median, not best'}
    lines = ['## Auditoría del dominio público', '',
             'Lighthouse CLI es una medición independiente de laboratorio; '
             'no equivale a la puntuación oficial de PageSpeed ni a datos de usuarios reales.']
    key = os.getenv('PAGESPEED_API_KEY', '').strip()
    api_enabled = os.getenv('SIC_PSI_MODE', 'off') == 'daily'
    blocked = None
    any_unavailable = False
    for strategy in ('mobile', 'desktop'):
        entry = {}
        if api_enabled and key and not blocked:
            try:
                entry['google_api'] = google(strategy, key)
                entry['api_status'] = 'success'
            except Exception as exc:
                entry['api_status'] = reason(exc)
                if isinstance(exc, HTTPError) and exc.code == 429:
                    blocked = 'HTTP 429: cuota agotada; sin repetir en este ciclo'
                    entry['api_status'] = blocked
                print(f'::warning::PageSpeed {strategy}: {entry["api_status"]}')
        elif blocked:
            entry['api_status'] = 'skipped: ' + blocked
        elif not api_enabled:
            entry['api_status'] = 'skipped: reservado a auditoría diaria'
        else:
            entry['api_status'] = 'skipped: PAGESPEED_API_KEY no configurada'
        count = sample_count(strategy)
        successes, errors = [], []
        for sample in range(count):
            try:
                successes.append(laboratory(strategy))
            except Exception as exc:
                errors.append(reason(exc))
                print(f'::warning::Lighthouse {strategy} run {sample+1}: {reason(exc)}')
        entry['lab_attempts'] = count
        entry['lab_errors'] = errors
        report['results'][strategy] = entry
        lines += ['', f'### {strategy}', f'- Google PSI API: {entry["api_status"]}']
        if 'google_api' in entry:
            lines.append('- Google PSI: ' + ', '.join(
                f'{c} {v}/100' for c,v in entry['google_api']['scores'].items()))
            lines.append('- Datos de campo: ' + entry['google_api']['field_data'])
        if successes:
            entry['lab'] = aggregate(successes)
            lab = entry['lab']
            lines.append(f'- Lighthouse CLI: {len(successes)}/{count} mediciones válidas')
            lines += [f'- Mediana {c}: {v:g}/100' for c, v in lab['median_scores'].items()]
            lines.append('- Rendimiento de cada muestra: ' + ', '.join(
                str(s['performance']) for s in lab['sample_scores']))
            lines += [f'- {m}: {v["display"]}' for m,v in lab['representative']['metrics'].items()]
            failures = lab['representative']['failing_audits']
            for cat, audits in failures.items():
                if audits:
                    lines.append(f'- Auditorías a revisar ({cat}): ' + ', '.join(
                        f'{a["id"]} ({a["score"]}/100)' for a in audits))
            for item in lab['representative'].get('deprecations', []):
                lines.append(f'- API obsoleta: {item["message"]} · origen: {item["source"]}')
            if errors:
                lines.append('- Aviso: muestra incompleta; no se deben comparar medianas sin cautela.')
        else:
            lines.append('- Lighthouse CLI: sin mediciones válidas.')
            any_unavailable = True
    Path('pagespeed-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    summary = '\n'.join(lines)+'\n'
    print(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as output:
            output.write(summary)
    return int(any_unavailable)


if __name__ == '__main__':
    raise SystemExit(main())
