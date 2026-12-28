"""Refresh only the marked README section, using unauthenticated public data."""
from pathlib import Path
from collections import Counter
from urllib.request import urlopen
import json, re

user = 'Bharadwaj35498'
root = Path(__file__).resolve().parent
start, end = '<!-- auto:start -->', '<!-- auto:end -->'

def fetch():
    rows = []
    page = 1
    while True:
        with urlopen(f'https://api.github.com/users/{user}/repos?type=owner&per_page=100&page={page}', timeout=30) as response:
            batch = json.load(response)
        rows.extend(batch)
        if len(batch) < 100:
            return rows
        page += 1

def render(rows):
    projects = [r for r in rows if r['private'] is False and not r['fork']
                and r['owner']['login'].lower() == user.lower()
                and r['name'].lower() != user.lower()
                and re.fullmatch(r'[A-Za-z0-9_.-]+', r['name'])]
    if not projects:
        raise ValueError('No public projects returned')
    counts = Counter(r['language'] for r in projects if r['language'])
    recent = sorted((r for r in projects if r['pushed_at'] and not r['archived']),
                    key=lambda r:r['pushed_at'], reverse=True)[:3]
    lines = [f"**{len(projects)} original repositories** · {len(counts)} primary languages", '',
             'Most common primary languages by repository count', '',
             ' · '.join(f"`{lang}` × {n}" for lang,n in counts.most_common(4)), '',
             '**Latest pushes**', '']
    for r in recent:
        name = r['name']
        lines.append(f"- {r['pushed_at'][:10]} · [{name}](https://github.com/{user}/{name})")
    return '\n'.join(lines)

def update(rows):
    path = root / 'README.md'
    old = path.read_text(encoding='utf8')
    if old.count(start)!=1 or old.count(end)!=1 or old.index(start)>old.index(end):
        raise ValueError('Check README markers')
    new = old.split(start)[0]+start+'\n'+render(rows)+'\n'+end+old.split(end)[1]
    if old != new:
        path.write_text(new, encoding='utf8', newline='\n')

if __name__ == '__main__':
    from dashboard import dashboard
    rows = fetch()
    with urlopen(f'https://github.com/users/{user}/contributions', timeout=30) as response:
        dashboard(response.read().decode('utf8'), rows)
    update(rows)
