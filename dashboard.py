from datetime import date
from math import dist
import re
from pathlib import Path
assets=Path(__file__).resolve().parent/'assets'
def svg(name,h,body):
    content=f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}" font-family="Arial,sans-serif" fill="#eff6ff">{body}</svg>'
    (assets/name).write_text(content,encoding='utf8')

def dashboard(source,rows):
    days={}
    for d,y,x,level,n in re.findall(r'data-date="([0-9-]+)" id="contribution-day-component-(\d+)-(\d+)" data-level="(\d)".*?</td>\s*<tool-tip[^>]*>(No|[0-9,]+) contributions? on',source,re.S):
        days[d]=(int(x),int(y),int(level),int(n.replace(',','')) if n!='No' else 0)
    keys=sorted(days)
    if len(keys)<365 or (date.fromisoformat(keys[-1])-date.fromisoformat(keys[0])).days!=len(keys)-1:
        raise ValueError('Incomplete public calendar')
    active=best=run=total=0
    for d in keys:
        n=days[d][-1]
        total+=n
        active+=bool(n)
        run=run+1 if n else 0
        best=max(run,best)
    projects=[r for r in rows if not r['private'] and not r['fork'] and r['name'].lower()!='bharadwaj35498']
    print(keys[0],keys[-1],total,active,run,best)
    mint='#74f6d6'
    lilac='#bd9fff'
    s=''
    for x,color,title,stats in [(0,mint,'GITHUB STATS',[(total,'Contributions'),(len(projects),'Original repos'),(sum(r['stargazers_count'] for r in projects),'Stars earned')]),(550,lilac,'STREAKS',[(active,'Active days'),(run,'Current days'),(best,'Best days')])]:
        s+=f'<g transform="translate({x} 0)"><rect width="530" height="198" fill="#0c1427" rx="18"/><path d="M26 57H504" stroke="#29364d"/><text x="26" y="38" fill="{color}" font-size="19" font-weight="bold" letter-spacing="3">{title}</text>'
        s+=f'<path d="M431 32h18l7-12 10 23 9-16 5 5h23" fill="none" stroke="{color}" stroke-width="3"/>'
        for i,(value,label) in enumerate(stats):
            cx=96+169*i
            s+=f'<g text-anchor="middle"><text x="{cx}" y="125" font-weight="bold" fill="{color}" font-size="52">{value}</text><text x="{cx}" y="161" fill="#c4d2e8" font-size="20">{label}</text></g>'
        s+='</g>'
    svg('stats.svg',198,s)
    s='<rect width="1080" height="222" fill="#0c1427" rx="18"/><text x="30" y="42" font-weight="bold" font-size="20" letter-spacing="2">CONTRIBUTION SNAKE</text>'
    s+=f'<text x="1050" y="42" text-anchor="end" font-size="19" fill="#adbed9">{keys[0]}  —  {keys[-1]}</text>'
    path=[(-10,126)]
    times={}
    length=0
    for x,y,l,n in sorted(days.values()):
        if l:
            p=(35+x*19,72+y*19)
            length+=dist(path[-1],p)
            times[p]=length
            path.append(p)
    length+=dist(path[-1],(1100,126))
    path.append((1100,126))
    for x,y,l,n in days.values():
        a,b=35+x*19,72+y*19
        color=['#202d46','#226063','#269b8d','#49d7b0',mint][l]
        s+=f'<rect x="{a-7}" y="{b-7}" width="15" height="15" rx="4" fill="{color}">'
        if l:
            t=times[a,b]/length
            s+=f'<animate attributeName="fill" begin="-8s" dur="16s" repeatCount="indefinite" calcMode="discrete" values="{color};#202d46;{color}" keyTimes="0;{t:.6f};1"/>'
        s+='</rect>'
    for i in reversed(range(13)):
        px=555-14*i
        py=129
        curve='M'+' L'.join(f'{x-px} {y-py}' for x,y in path)
        s+=f'<g transform="translate({px} {py})"><g><animateMotion path="{curve}" dur="16s" begin="{-8+i*14*16/length:.5f}s" repeatCount="indefinite" rotate="auto"/><rect x="-9" y="-9" width="18" height="18" rx="6" fill="{lilac if i else "#f6eaff"}" opacity="{1-i*.057}"/>'
        if not i:
            s+='<path d="M4 -6v4M4 2v4" stroke="#090e1d" stroke-width="3"/>'
        s+='</g></g>'
    svg('snake.svg',222,s)


