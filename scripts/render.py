"""Generate a GitHub profile data specimen. Python stdlib only."""
import argparse, collections, datetime as dt, html, json, math, os, pathlib, random, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]; ASSETS=ROOT/'assets'; ASSETS.mkdir(exist_ok=True)
INK='#171918'; PAPER='#eae8df'; RED='#e7472b'; GREY='#77786f'; LIGHT='#c7c5ba'; BLUE='#3857a0'
def t(x,y,s,size=14,fill=INK,weight=400,mono=False,anchor='start'):
    family='monospace' if mono else 'Arial, Helvetica, sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
def line(x,y,x2,y2,c=INK,w=1): return f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke="{c}" stroke-width="{w}" fill="none"/>'
def circle(x,y,r,fill=INK):return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}"/>'
def rect(x,y,w,h,fill):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
def svg(w,h,parts,title,bg=PAPER):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title>{rect(0,0,w,h,bg)}'+''.join(parts)+'</svg>\n'
def write(name,s): (ASSETS/name).write_text(s,encoding='utf-8')
def hero():
    p=[t(30,39,'D / 003',14,RED,700,True),t(950,39,'FIELD NOTES — INDEPENDENT ENGINEERING',12,INK,400,True,'end'),line(30,56,950,56),t(28,142,'DEVANAND',95,INK,700),t(28,228,'PUZHAKKOOL',95,INK,700),t(33,270,'AI SYSTEMS / AGENTS / INFRASTRUCTURE',15,RED,700,True),line(30,291,950,291),t(33,319,'01  /  KERALA, INDIA',12,INK,400,True),t(950,319,'BUILD  /  TEST  /  ITERATE',12,INK,400,True,'end')]
    # Interference-pattern emblem: deterministic geometry, not data.
    p += ['<defs><clipPath id="mark"><rect x="745" y="70" width="205" height="205"/></clipPath></defs><g clip-path="url(#mark)">',rect(745,70,205,205,INK)]
    for i in range(27):
        y=73+i*8
        p.append(f'<path d="M745 {y} Q {832+36*math.sin(i*.27):.1f} {y+66} 950 {y-17}" fill="none" stroke="{PAPER if i%5 else RED}" stroke-width="2.1"/>')
    p+=['</g>',t(756,263,'FIG. 00',10,PAPER,700,True)]
    return svg(980,340,p,'Devanand Puzhakkool — Field Notes')
def project(name,number,tag,desc,stack,kind):
    p=[rect(0,0,980,200,INK),t(25,32,number+' / '+tag,12,'#f36b50',700,True),t(25,95,name,54,PAPER,700),t(27,129,desc,17,PAPER),t(27,170,stack,12,'#c7c5ba',400,True),line(636,20,636,180,'#64655e')]
    if kind==0:
        # opposing agents with a deterministic merge gate
        for x,y,label in [(686,55,'PATCH'),(686,145,'REVIEW'),(830,100,'GATE')]:
            p.extend([circle(x,y,23,RED if label=='GATE' else PAPER),t(x,y+4,label,9,INK,700,True,'middle')])
        p += [f'<path d="M710 55H755V145H710 M755 100H807 M853 100H934" stroke="{PAPER}" fill="none" stroke-width="1.5"/>',t(938,104,'>',15,RED,700,True)]
    elif kind==1:
        for i in range(6):
            p += [line(670,45+i*22,731,45+i*22,PAPER,2),line(731,45+i*22,810,100,'#77786f',1)]
        p += [circle(810,100,22,RED),line(832,100,920,100,PAPER,2),rect(920,83,29,34,PAPER),t(934,104,'[1]',11,INK,700,True,'middle')]
    else:
        for i in range(38):
            x=660+i*7.5; a=9+43*math.exp(-((i-20)/5)**2)+8*math.sin(i*1.8)**2
            p += [line(x,100-a,x,100+a,RED if 16<=i<=23 else PAPER,1.5)]
        p += [line(660,100,950,100,'#77786f'),t(811,170,'SIGNAL / ALERT',10,PAPER,400,True,'middle')]
    return svg(980,200,p,name+' — '+desc,INK)
def fetch(query,variables,token):
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':variables}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'field-notes-renderer'})
    with urllib.request.urlopen(req,timeout=45) as r: result=json.load(r)
    if result.get('errors'): raise RuntimeError(str(result['errors']))
    return result['data']['user']
def live(token,login):
    q='''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    u=fetch(q,{'login':login},token); days=[d for w in u['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']]
    q='''query($login:String!,$after:String){user(login:$login){repositories(first:50,after:$after,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false){pageInfo{hasNextPage endCursor} nodes{languages(first:100,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}'''
    langs=collections.Counter(); after=None
    while True:
        r=fetch(q,{'login':login,'after':after},token)['repositories']
        for repo in r['nodes']:
            for e in repo['languages']['edges']: langs[e['node']['name']]+=e['size']
        if not r['pageInfo']['hasNextPage']:break
        after=r['pageInfo']['endCursor']
    return days,langs

def specimen(days,langs,mode):
    p=[t(28,37,'FIG. 04 / THE WORK LEAVES A TRACE',13,RED,700,True),t(952,37,mode,11,INK,700,True,'end'),line(28,52,952,52),t(28,101,'Activity specimen',40,INK,700),t(28,125,'ONE YEAR / SEVEN TRACKS / ONE MARK PER DAY',12,GREY,400,True)]
    cx,cy=280,344; rings=7; start=min((dt.date.fromisoformat(d['date']) for d in days),default=dt.date.today()); start-=dt.timedelta(days=(start.weekday()+1)%7)
    nweek=max(((dt.date.fromisoformat(d['date'])-start).days//7+1 for d in days),default=53)
    for j in range(rings): p.append(f'<circle cx="{cx}" cy="{cy}" r="{61+j*20}" fill="none" stroke="{LIGHT}" stroke-width=".6"/>')
    for w in range(nweek):
        a=w*2*math.pi/nweek-math.pi/2
        p.append(line(cx+187*math.cos(a),cy+187*math.sin(a),cx+193*math.cos(a),cy+193*math.sin(a),GREY if w%4 else INK,.7))
    # date determines track and angle, logarithmic mark length and color encode count.
    for d in days:
        date=dt.date.fromisoformat(d['date']); idx=(date-start).days; w,j=divmod(idx,7); a=2*math.pi*w/nweek-math.pi/2; r=61+j*20; count=d['contributionCount']
        x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if count==0: p.append(circle(x,y,1.05,LIGHT));continue
        half=min(8,2+1.65*math.log2(count+1)); c=RED if count>=5 else INK
        p.append(line(cx+(r-half)*math.cos(a),cy+(r-half)*math.sin(a),cx+(r+half)*math.cos(a),cy+(r+half)*math.sin(a),c,1.8));p.append(circle(x,y,1.1,c))
    total=sum(d['contributionCount'] for d in days); active=sum(d['contributionCount']>0 for d in days)
    p += [t(cx,cy+1,str(total) if days else '—',36,INK,700,False,'middle'),t(cx,cy+20,'EVENTS',10,GREY,700,True,'middle'),line(510,145,510,532),t(550,181,'TIME / MATERIAL',13,RED,700,True),t(550,239,str(active) if days else '—',55,INK,700),t(550,263,'ACTIVE DAYS',12,GREY,400,True),t(550,316,'READING THE SPECIMEN',12,INK,700,True),circle(555,344,2,LIGHT),t(569,348,'No contributions',14),line(550,373,560,373,INK,2),t(569,378,'1–4 contributions',14),line(550,401,560,401,RED,2),t(569,406,'5+ contributions',14),t(550,441,'Angle: week / radius: day of week',13,GREY),t(550,462,'Stroke length: log-scaled count',13,GREY),t(550,493,f'{days[0]["date"]} — {days[-1]["date"]}' if days else 'Run the refresh workflow to populate.',12,INK,400,True),line(28,552,952,552),t(28,576,'GITHUB CONTRIBUTION CALENDAR / API-RETURNED COUNTS',11,GREY,400,True)]
    return svg(980,600,p,'Activity specimen — '+mode)
def spectrum(langs,mode):
    p=[t(28,37,'FIG. 05 / LANGUAGE MATERIALS',13,RED,700,True),t(952,37,mode,11,INK,700,True,'end'),line(28,52,952,52),t(28,101,'Code spectrum',40,INK,700),t(28,126,'PUBLIC OWNED NON-FORK REPOSITORIES / SOURCE BYTES',12,GREY,400,True)]
    total=sum(langs.values()); entries=langs.most_common(6); other=total-sum(v for _,v in entries)
    if other:entries.append(('Other',other))
    colors=[INK,RED,BLUE,'#8b8466','#838d9a','#b18f78','#b5b4a9']; x0=30; width=920; x=x0
    # contiguous proportional sections, split into fine parallel strands as printmaking texture.
    for i,(name,v) in enumerate(entries):
        w=width*v/total; c=colors[i]; p.append(rect(x,153,w,93,c))
        for y in range(157,246,7):p.append(line(x,y,x+w,y,PAPER,.75))
        x+=w
    if not total:p += [rect(30,153,920,93,LIGHT),t(490,206,'AWAITING DATA',13,INK,700,True,'middle')]
    for i,(name,v) in enumerate(entries):
        col=i%3; row=i//3; x=30+col*310; y=280+row*48
        p += [rect(x,y-12,9,9,colors[i]),t(x+17,y-3,name,14,INK,700),t(x+17,y+15,f'{100*v/total:.1f}%  /  {v:,} B',11,GREY,400,True)]
    p += [line(28,423,952,423),t(28,448,'BYTE SHARE, NOT A MEASURE OF PROFICIENCY',11,GREY,400,True)]
    return svg(980,470,p,'Code spectrum — '+mode)
def main():
    a=argparse.ArgumentParser(); a.add_argument('--mode',choices=['live','empty','demo'],default='live');a.add_argument('--login',default='CodeByD3v');args=a.parse_args()
    if args.mode=='live': days,langs=live(os.environ['GH_TOKEN'],args.login); label='LIVE SNAPSHOT / '+dt.date.today().isoformat()
    elif args.mode=='demo':
        rng=random.Random(19); start=dt.date(2025,12,9);days=[{'date':str(start+dt.timedelta(days=i)),'contributionCount':rng.choice([0,0,0,1,2,3,5,8,13]) if i%53<35 else 0} for i in range(365)];langs=collections.Counter({'Python':630,'TypeScript':170,'JavaScript':90,'SQL':45,'Shell':30,'HTML':20,'CSS':15});label='DEMO / SYNTHETIC DATA'
    else:days=[];langs=collections.Counter();label='AWAITING FIRST REFRESH'
    write('cover.svg',hero());write('janus.svg',project('JANUS','01','AGENTIC ENGINEERING','Adversarial agents. Deterministic merge authority.','MCP / PYTHON / DOCKER / POSTGRESQL',0));write('citeflow.svg',project('CITEFLOW','02','RETRIEVAL SYSTEMS','Hybrid retrieval. Answers grounded in evidence.','BM25 / BGE-M3 / CHROMADB / RAG',1));write('cyber-defence.svg',project('CYBER DEFENCE','03','APPLIED ML','Network intrusion detection with explainable alerts.','RANDOM FOREST / ZEEK / MITRE ATT&CK',2));write('activity.svg',specimen(days,langs,label));write('spectrum.svg',spectrum(langs,label))
if __name__=='__main__':main()
