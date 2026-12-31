from datetime import date
from math import dist
import re
from pathlib import Path
assets=Path(__file__).resolve().parent/'assets'
def fireworks(content,h,light=False):
    """Frame the graphic without masking its text or calendar."""
    bg,teal,violet,gold=('#f1f5fb','#008471','#7848c5','#c26b14') if light else ('#0b0b0d','#67ffe0','#bd94ff','#ffe097')
    W,H=1152,h+72
    frame=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
@keyframes bloom{{0%,100%{{opacity:0;transform:scale(.1)}}5%{{opacity:1}}22%{{opacity:0;transform:scale(1.08)}}23%,99%{{opacity:0}}}}
@keyframes trail{{to{{stroke-dashoffset:-{2*(W+H-144)}}}}}
@media (prefers-reduced-motion:no-preference){{
.burst{{animation:bloom 7s ease-out infinite}}
.trail{{animation:trail 18s linear infinite}}
}}
</style>
<rect width="{W}" height="{H}" rx="30" fill="{bg}"/>
<rect x="18" y="18" width="{W-36}" height="{H-36}" rx="18" stroke="{violet}" opacity=".32" fill="none"/>
<rect class="trail" x="18" y="18" width="{W-36}" height="{H-36}" rx="18" stroke="{teal}" stroke-width="2" stroke-linecap="round" stroke-dasharray="66 620" fill="none"/>
<g transform="translate(36 36)">{content}</g>'''
    for i,(x,y) in enumerate([(36,36),(W-36,H-36),(W//2,17),(36,H-36),(W-36,36),(W//2,H-17)]):
        color=(teal,gold,violet)[i%3]
        frame+=f'<g transform="translate({x} {y})"><g class="burst" style="animation-delay:-{i*1.16+.58:.2f}s" opacity=".7">'
        for j in range(16):
            r=26+(j*7)%15
            frame+=f'<g transform="rotate({j*22.5})"><path d="M0 {r-11}v8" stroke="{color}" stroke-width="{1.4+j%2}" stroke-linecap="round"/><circle cy="{r+3}" r="1.5" fill="{gold if j%3==0 else color}"/></g>'
        frame+='</g></g>'
    return frame+'</svg>'


def svg(name,h,body):
    content=f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}" font-family="Arial,sans-serif" fill="#eff6ff">{body}</svg>'
    (assets/name).write_text(fireworks(content,h) if name=='snake.svg' else content,encoding='utf8')
    for a,b in {'#f6eaff':'#b999ff','#0b0b0d':'#f1f5fb','#eff6ff':'#12203c','#c4d2e8':'#354863','#74f6d6':'#007762','#bd9fff':'#6547ba','#adbed9':'#415472','#25252b':'#dbe4f1','#565660':'#b3c2d5','#226063':'#95dfd2','#269b8d':'#48bfa9','#49d7b0':'#179883'}.items():
        content=content.replace(a,b)
    (assets/name.replace('.svg','-light.svg')).write_text(fireworks(content,h,True) if name=='snake.svg' else content,encoding='utf8')

def dashboard(source,rows,badges):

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
    panels(days,projects,badges)
    mint='#74f6d6'
    lilac='#bd9fff'
    s=''
    for x,color,title,stats in [(0,mint,'GITHUB STATS',[(total,'Contributions'),(len(projects),'Original repos'),(sum(r['stargazers_count'] for r in projects),'Stars earned')]),(550,lilac,'STREAKS',[(active,'Active days'),(run,'Current days'),(best,'Best days')])]:
        s+=f'<g transform="translate({x} 0)"><rect width="530" height="198" fill="#0b0b0d" rx="18"/><path d="M26 57H504" stroke="#38383e"/><text x="26" y="38" fill="{color}" font-size="19" font-weight="bold" letter-spacing="3">{title}</text>'
        s+=f'<path d="M431 32h18l7-12 10 23 9-16 5 5h23" fill="none" stroke="{color}" stroke-width="3"/>'
        for i,(value,label) in enumerate(stats):
            cx=96+169*i
            s+=f'<g text-anchor="middle"><text x="{cx}" y="125" font-weight="bold" fill="{color}" font-size="52">{value}</text><text x="{cx}" y="161" fill="#c4d2e8" font-size="20">{label}</text></g>'
        s+='</g>'
    svg('stats.svg',198,s)
    s='<rect width="1080" height="222" fill="#0b0b0d" rx="18"/><text x="30" y="42" font-weight="bold" font-size="20" letter-spacing="2">CONTRIBUTION SNAKE</text>'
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
        color=['#25252b','#226063','#269b8d','#49d7b0',mint][l]
        s+=f'<rect x="{a-7}" y="{b-7}" width="15" height="15" rx="4" fill="{color}">'
        if l:
            t=times[a,b]/length
            s+=f'<animate attributeName="fill" begin="-8s" dur="16s" repeatCount="indefinite" calcMode="discrete" values="{color};#25252b;{color}" keyTimes="0;{t:.6f};1"/>'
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

from collections import Counter
from html import escape
from math import cos, sin, pi

def panels(days, projects, badges):
    keys=sorted(days)
    total=sum(v[-1] for v in days.values())
    scale=max(100,((total+99)//100)*100)
    angle=240*total/scale
    s='<rect width="1080" height="280" rx="18" fill="#0b0b0d"/>'
    def label(x,y,t,size=20,color='#c4d2e8',anchor='start'):
        return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(str(t))}</text>'
    def point(a,r):
        a=(a+150)*pi/180
        return f'{154+r*cos(a):.2f} {153+r*sin(a):.2f}'
    for i in range(61):
        col='#74f6d6' if i*4<=angle else '#565660'
        s+=f'<path d="M{point(i*4,99 if i%5 else 90)} L{point(i*4,110)}" stroke="{col}" stroke-width="5"/>'
    s+=f'<g transform="rotate({angle} 154 153)"><path d="M80 196l10 -13 5 10Z" fill="#fc637b"/><animateTransform attributeName="transform" type="rotate" from="0 154 153" to="{angle} 154 153" dur="2s" fill="freeze"/></g>'
    s+=label(154,153,total,48,'#74f6d6','middle')+label(154,182,'Contributions',19,anchor='middle')+label(154,247,f'Scale  0 – {scale}',17,anchor='middle')
    weeks=Counter()
    for x,y,l,n in days.values(): weeks[x]+=n
    peak=max(1,max(weeks.values()))
    s+=label(316,50,'Weekly contributions',26,'#eff6ff')+label(1040,50,f'Peak  {peak}',20,'#bd9fff','end')
    width=717/len(weeks)
    for i,x in enumerate(sorted(weeks)):
        h=max(4,weeks[x]*133/peak)
        c='#bd9fff' if weeks[x] else '#565660'
        s+=f'<rect x="{316+i*width:.1f}" y="{205-h:.1f}" rx="2" width="{width-3:.1f}" height="{h:.1f}" fill="{c}"/>'
    for y in (72,139,205):
        s+=f'<path d="M316 {y}h720" stroke="#565660" stroke-dasharray="2 6"/>'
    s+=label(316,247,keys[0],18)+label(1036,247,keys[-1],18,anchor='end')
    svg('activity.svg',280,s)
    counts=Counter(p['language'] or 'Unclassified' for p in projects)
    height=max(82+96*len(badges),88+40*len(counts))
    s=f'<rect width="1080" height="{height}" rx="18" fill="#0b0b0d"/>'
    s+=label(32,46,'Primary languages by repository',25,'#eff6ff')+label(711,46,'GitHub achievements',25,'#eff6ff')
    for i,(lang,n) in enumerate(sorted(counts.items(),key=lambda t:(-t[1],t[0]))):
        y=90+i*40
        s+=label(32,y,lang,20)+label(614,y,n,21,'#eff6ff')
        s+=f'<rect x="245" y="{y-14}" width="340" height="13" rx="6" fill="#25252b"/><rect x="245" y="{y-14}" width="{340*n/max(counts.values())}" height="13" rx="6" fill="#74f6d6"/>'
    for i,badge in enumerate(badges):
        y=68+i*96
        s+=f'<rect x="700" y="{y}" width="345" height="80" fill="#25252b" rx="14"/><g transform="translate(747 {y+40})"><path d="M-18 0l9-19h18l9 19-9 19h-18Z" fill="none" stroke="#bd9fff" stroke-width="3"/><path d="M-9 0l6 6 12-13" fill="none" stroke="#74f6d6" stroke-width="4"/></g>'+label(790,y+49,badge,24,'#eff6ff')
    if not badges:
        s+=label(701,116,'See GitHub for badges',20)
    svg('languages.svg',height,s)

