#!/usr/bin/env python3
"""Write a strict Content-Security-Policy into site/staticwebapp.config.json.

Every inline <script> in site/index.html is allowed by its SHA-256 hash, so the
browser refuses any script that isn't part of the site (for example one injected
by a malicious link or a tampered file). Run it after editing index.html; the
deploy workflow also runs it automatically, so the hashes can't fall out of date.
Usage: python3 tools/csp.py [--check]
"""
import base64, hashlib, json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / 'site'
html = (root / 'index.html').read_text(encoding='utf-8')
hashes = []
for attrs, body in re.findall(r'<script([^>]*)>(.*?)</script>', html, re.S):
    if 'src=' in attrs:
        continue
    t = re.search(r'type="([^"]+)"', attrs)
    if t and t.group(1) not in ('text/javascript', 'module'):
        continue  # data blocks such as application/json are never run
    hashes.append("'sha256-%s'" % base64.b64encode(hashlib.sha256(body.encode('utf-8')).digest()).decode())
csp = '; '.join([
    "default-src 'self'",
    "script-src 'self' " + ' '.join(hashes),
    "style-src 'self' 'unsafe-inline'",
    "font-src 'self'",
    "img-src 'self' data: blob:",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
    "upgrade-insecure-requests",
])
cfg_path = root / 'staticwebapp.config.json'
cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
old = cfg.get('globalHeaders', {}).get('Content-Security-Policy')
if '--check' in sys.argv:
    sys.exit(0 if old == csp else 'CSP is out of date: run python3 tools/csp.py')
cfg.setdefault('globalHeaders', {})['Content-Security-Policy'] = csp
cfg_path.write_text(json.dumps(cfg, indent=2) + '\n', encoding='utf-8')
# keep the ready-made sign-in config in step (same headers and exclusions)
alt = root.parent / 'staticwebapp.config.with-signin.json'
if alt.exists():
    a = json.loads(alt.read_text(encoding='utf-8'))
    a['globalHeaders'] = cfg['globalHeaders']
    a['navigationFallback']['exclude'] = cfg['navigationFallback']['exclude']
    a.setdefault('mimeTypes', {}).update(cfg.get('mimeTypes', {}))
    alt.write_text(json.dumps(a, indent=2) + '\n', encoding='utf-8')
print(f'{len(hashes)} inline scripts hashed; CSP written to {cfg_path.name}')
