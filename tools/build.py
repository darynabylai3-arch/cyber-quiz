import json,re
d=json.load(open('/Users/darn/cyber-quiz/tools/parsed.json'))
import base64,urllib.request,os,hashlib
cache='/Users/darn/cyber-quiz/raw/img'; os.makedirs(cache,exist_ok=True)
def embed(u):
    f=os.path.join(cache,hashlib.md5(u.encode()).hexdigest())
    if not os.path.exists(f):
        r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}); open(f,'wb').write(urllib.request.urlopen(r,timeout=30).read())
    ext=u.rsplit('.',1)[-1].lower(); mt={'jpg':'jpeg','png':'png','gif':'gif'}.get(ext,'jpeg')
    return 'data:image/%s;base64,%s'%(mt,base64.b64encode(open(f,'rb').read()).decode())
out={}
for k,v in d.items():
    L=[]
    for q in v['questions']:
        if 'exhibit' in q['q'].lower() and not q['img']: continue
        e=q['exp']
        e=re.sub(r'^Explanation:\s*','',e)
        e=re.sub(r'^Topic [\d.]+\s*(\(Topic [\d.]+\))?\s*','',e).strip()
        L.append({'q':q['q'],'img':[embed(u) for u in q['img']],'code':q['code'].strip('\n'),'opts':q['opts'],'correct':q['correct'],'exp':e})
    out[k]=L

MODN={1:'Cybersecurity Threats, Vulnerabilities, and Attacks',2:'Securing Networks',3:'Attacking the Foundation',4:'Attacking What We Do',5:'Wireless Network Communication',6:'Network Security Infrastructure',7:'The Windows Operating System',8:'Linux Overview',9:'System and Endpoint Protection',10:'Cybersecurity Principles, Practices, and Processes',11:'Understanding Defense',12:'System and Network Defense',13:'Access Control',14:'Access Control Lists',15:'Firewall Technologies',16:'Zone-Based Policy Firewalls',17:'Cloud Security',18:'Cryptography',19:'Technologies and Protocols',20:'Network Security Data',21:'Evaluating Alerts',22:'Governance and Compliance',23:'Network Security Testing',24:'Threat Intelligence',25:'Endpoint Vulnerability Assessment',26:'Risk Management and Security Controls',27:'Digital Forensics and Incident Analysis and Response'}
mods=[]
for x in json.load(open('/Users/darn/cyber-quiz/tools/pdfquiz.json')):
    qs=[]
    for q in x['questions']:
        if re.match(r'^Match\b',q['q']) or re.search(r'exhibit',q['q'],re.I): continue
        if len(q['correct'])>1 and not re.search(r'Select|Choose',q['q']): continue
        qs.append({'q':q['q'],'code':'','opts':q['opts'],'correct':q['correct'],'exp':''})
    if qs: mods.append({'m':x['module'],'name':MODN[x['module']],'qs':qs})
print('module quizzes',len(mods),sum(len(m['qs']) for m in mods))
t=open('/Users/darn/cyber-quiz/src/template.html',encoding='utf8').read()
g=open('/Users/darn/cyber-quiz/src/guide.html',encoding='utf8').read()
js=json.dumps(out,ensure_ascii=False).replace('</','<\\/')
t=t.replace('__MODS__',json.dumps(mods,ensure_ascii=False).replace('</','<\\/')).replace('__GUIDE__',g).replace('__GUIDE_EN__',open('/Users/darn/cyber-quiz/src/guide_en.html',encoding='utf8').read()+open('/Users/darn/cyber-quiz/src/guide_extra_en.html',encoding='utf8').read()).replace('__DATA__',js)
open('/Users/darn/cyber-quiz/index.html','w',encoding='utf8').write(t)
print({k:len(v) for k,v in out.items()},len(t))
