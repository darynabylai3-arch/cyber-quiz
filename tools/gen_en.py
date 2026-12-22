import pymupdf,re,json,html
E=html.escape
d=pymupdf.open('/Users/darn/Downloads/Cybersecurity-Essentials-Final-prep.pdf')
# ---------- module summaries (verbatim, PDF part 1) ----------
rows=[]
for pn in range(1,20):
    for b in d[pn].get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            sp=l['spans'];t=''.join(s['text'] for s in sp).replace('\xa0',' ').strip()
            if not t or re.fullmatch(r'\d+ / \d+',t): continue
            rows.append(('Bold' in sp[0]['font'],round(l['bbox'][2]),t))
summ={};cur=None;sec=None
skip=re.compile(r'^(Часть 1|\d+\.\d+(\.\d+)? .*(Summary|What [Dd]id I [Ll]earn.*|Quiz)$|Scroll to begin|Click (on )?(the|each of the) headings.*|.*Summary$|\d+\.\d+ .*)')
for bold,x1,t in rows:
    m=re.match(r'^Module (\d+)\. ',t)
    if bold and m: cur=int(m.group(1));summ[cur]=[];sec=None;continue
    if cur is None: continue
    if bold and skip.match(t) and not re.match(r'^\d+\.\d+\.\d+',t) : 
        if re.search(r'Summary$|Learn|Quiz|Click|Scroll',t) or re.match(r'^\d+\.\d+ ',t): continue
    if bold and re.match(r'^\d+\.\d+\.\d+ ',t): continue
    if t.startswith('Scroll to begin') or t.startswith('Click '): continue
    if bold:
        summ[cur].append(['h',t]);sec=None;continue
    if sec is None or summ[cur][-1][0]!='p':
        summ[cur].append(['p',t]);sec=1
    else:
        # continue previous paragraph unless previous line ended short
        summ[cur][-1][1]+=' '+t if not summ[cur][-1][1].endswith('-') else t
    summ[cur][-1].append(x1) if len(summ[cur][-1])==2 else summ[cur][-1].__setitem__(2,x1)
    if x1<520: sec=None   # short line = paragraph end
MODN={1:'Cybersecurity Threats, Vulnerabilities, and Attacks',2:'Securing Networks',3:'Attacking the Foundation',4:'Attacking What We Do',5:'Wireless Network Communication',6:'Network Security Infrastructure',7:'The Windows Operating System',8:'Linux Overview',9:'System and Endpoint Protection',10:'Cybersecurity Principles, Practices, and Processes',11:'Understanding Defense',12:'System and Network Defense',13:'Access Control',14:'Access Control Lists',15:'Firewall Technologies',16:'Zone-Based Policy Firewalls',17:'Cloud Security',18:'Cryptography',19:'Technologies and Protocols',20:'Network Security Data',21:'Evaluating Alerts',22:'Governance and Compliance',23:'Network Security Testing',24:'Threat Intelligence',25:'Endpoint Vulnerability Assessment',26:'Risk Management and Security Controls',27:'Digital Forensics and Incident Analysis and Response'}
# ---------- exam facts (verbatim) ----------
P=json.load(open('/Users/darn/cyber-quiz/tools/parsed.json'))
def clean_exp(e):
    e=re.sub(r'^Explanation:\s*','',e)
    e=re.sub(r'^(Topic [\d.]+\s*(\(Topic [\d.]+\))?\s*)','',e).strip()
    return e
def topic(e,default):
    m=re.findall(r'Topic (\d+)\.\d',e)
    return int(m[-1]) if m else default
seen=set()
def facts_for(exam,mods,final=False):
    by={m:[] for m in mods}; mt={m:[] for m in mods}
    for q in P[exam]['questions']:
        if q['q'] in seen or 'exhibit' in q['q'].lower(): continue
        seen.add(q['q'])
        m=topic(q['exp'],mods[0]); m=m if m in by else mods[0]
        by[m].append(q)
    for q in P[exam]['matches']:
        if q['q'] in seen: continue
        seen.add(q['q'])
        m=topic(q['exp'],mods[0]); m=m if m in mt else mods[0]
        mt[m].append(q)
    return by,mt
def fact_html(q):
    ex=clean_exp(q['exp'])
    informative=len(ex)>=60 and not ex.startswith('Review')
    a=''.join('<li>✓ <mark>%s</mark></li>'%E(q['opts'][j]) for j in q['correct'])
    code='<pre>%s</pre>'%E(q['code']) if q.get('code') else ''
    img=''.join('<img class="qimg" src="%s" alt="exhibit">'%'IMG' for _ in [])
    return '<div class="fact"><div class="fq">%s</div>%s<ul class="fa">%s</ul>%s</div>'%(E(q['q']),code,a,('<div class="fx">%s</div>'%E(ex)) if informative else '')
def match_html(q):
    rows=[r for r in q.get('rows',[]) if len(r)>=2 and not any('No answer available' in c for c in r)]
    if not rows: return ''
    return '<div class="fact"><div class="fq">%s</div><table>%s</table></div>'%(E(re.sub(r'\s*Explanation:.*','',q['q'])),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%E(c) for c in r) for r in rows))
def sentences(p):
    parts=re.split(r'(?<=[.!?])\s+(?=[A-Z“"(])',p)
    out=[]
    for x in parts:
        if out and (re.search(r'(\b[A-Z]|U\.S|e\.g|i\.e|vs|etc|No|Fig)\.$',out[-1]) ):
            out[-1]+=' '+x
        else: out.append(x)
    return out
def module_html(m,by,mt):
    out=['<h3 id="m%d">Module %d. %s</h3>'%(m,m,E(MODN[m]))]
    out.append('<h4>Summary (from the course)</h4>')
    for kind,*rest in summ.get(m,[]):
        if kind=='h': out.append('<p class="sh"><b>%s</b></p>'%E(rest[0]))
        else: out.append('<ul class="sent">%s</ul>'%''.join('<li>%s</li>'%E(x) for x in sentences(rest[0])))
    if by[m] or mt[m]:
        out.append('<h4>Tested in the exam (question → correct answer → explanation)</h4>')
        out+= [fact_html(q) for q in by[m]]
        out+= [match_html(q) for q in mt[m]]
    return '\n'.join(out)
EXEN={'network':('Checkpoint 1','Network Security','Modules 1–6',list(range(1,7)),'g-net'),
'os':('Checkpoint 2','OS &amp; Endpoint Security','Modules 7–10',list(range(7,11)),'g-os'),
'defense':('Checkpoint 3','Network Defense','Modules 11–13',list(range(11,14)),'g-def'),
'firewall':('Checkpoint 4','Firewalls, Cryptography, Cloud','Modules 14–18',list(range(14,19)),'g-fw'),
'alerts':('Checkpoint 5','Evaluating Security Alerts','Modules 19–21',list(range(19,22)),'g-alerts'),
'vuln':('Checkpoint 6','Vulnerability Assessment &amp; Risk Management','Modules 22–26',list(range(22,27)),'g-vuln'),
'incident':('Checkpoint 7','Incident Response','Module 27',[27],'g-inc')}
secs={}
for k,(cp,name,rng,mods,sid) in EXEN.items():
    by,mt=facts_for(k,mods)
    body='\n'.join(module_html(m,by,mt) for m in mods)
    secs[k]='<section id="%s" class="gsec">\n<h2><span class="badge">%s</span> %s · %s</h2>\n%s\n</section>\n'%(sid,cp,name,rng,body)
# final: only questions not already shown, grouped by module
by,mt=facts_for('final',list(range(1,28)))
fb=['<section id="g-final" class="gsec">\n<h2><span class="badge">Final</span> Cybersecurity Essentials · extra facts tested in the final exam</h2>\n<p>Everything from checkpoints 1–7 above also applies. Below are the final-exam questions not already shown there, grouped by module.</p>']
for m in range(1,28):
    if by[m] or mt[m]:
        fb.append('<h3 id="fm%d">Module %d. %s</h3>'%(m,m,E(MODN[m])))
        fb+= [fact_html(q) for q in by[m]]+[match_html(q) for q in mt[m]]
fb.append('</section>\n')
intro='''<p class="lead">Everything you need for the 7 checkpoints and the final. This English version uses the <b>original wording</b>: module summaries come verbatim from the course (“What did I learn in this module?”), and the tested facts use the original questions, correct answers and explanations. Highlighted text = the correct answer.</p>
<div class="tip"><b>How to use:</b> read a module summary → read the “Tested in the exam” list under it → take the matching checkpoint in “Practice” mode → retry your mistakes in “Review mistakes” mode. Matching questions are removed from the tests, but their answers are shown here as tables.</div>
'''
open('/Users/darn/cyber-quiz/src/guide_en.html','w').write(intro+secs['network']+secs['os']+secs['defense'])
cheat=open('/Users/darn/cyber-quiz/src/cheat_en.html').read()
open('/Users/darn/cyber-quiz/src/guide_extra_en.html','w').write(secs['firewall']+secs['alerts']+secs['vuln']+secs['incident']+'\n'.join(fb)+cheat)
print({k:len(v) for k,v in secs.items()},len('\n'.join(fb)))
for m in (1,10,27): print(m,len(summ[m]),[x[0] for x in summ[m]][:12])
