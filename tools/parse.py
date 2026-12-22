import re,json,sys,os
from bs4 import BeautifulSoup
raw='/Users/darn/cyber-quiz/raw'
files={'network':'network-security-checkpoint-exam-answers.html','os':'os-and-endpoint-security-checkpoint-exam-answers.html','defense':'checkpoint-exam-principles-practices-and-processes-of-network-defense-answers.html','firewall':'checkpoint-exam-firewalls-cryptography-and-cloud-security-answers.html','alerts':'checkpoint-exam-evaluating-security-alerts-answers.html','vuln':'checkpoint-exam-vulnerability-assessment-and-risk-management-answers.html','incident':'checkpoint-exam-incident-response-answers.html','final':'cybersecurity-essentials-final-quiz-answers-full-questions.html'}
out={}
for key,f in files.items():
    s=BeautifulSoup(open(os.path.join(raw,f),encoding='utf8').read(),'html.parser')
    c=s.select_one('.thecontent')
    qs=[];skipped=[];cur=None;title=None
    for el in c.children:
        if getattr(el,'name',None) is None: continue
        if el.name=='h3' and title is None: title=el.get_text(strip=True)
        if el.name=='p' and el.find('strong') and re.match(r'^\s*\d+\.\s',el.get_text()):
            if cur: qs.append(cur)
            cur={'q':re.sub(r'^\s*\d+\.\s*','',el.get_text(' ',strip=True)),'opts':[],'correct':[],'img':[],'exp':'','extra':'','code':''}
            for im in el.find_all('img'):
                cur['img'].append(im['src'])
        elif cur is not None:
            if el.name=='ul' and not cur['opts']:
                for li in el.find_all('li',recursive=False):
                    cur['opts'].append(li.get_text(' ',strip=True))
                    if 'correct_answer' in (li.get('class') or []): cur['correct'].append(len(cur['opts'])-1)
            elif el.find('pre') is not None and not cur['opts']:
                cur['code']=el.find('pre').get_text()
            elif el.name=='div' and 'message_box' in (el.get('class') or []):
                cur['exp']=el.get_text(' ',strip=True)
                cur['hasTable']=bool(el.find('table'))
                cur['rows']=[[td.get_text(' ',strip=True) for td in tr.find_all('td')] for tr in el.find_all('tr')]
            for im in el.find_all('img') if hasattr(el,'find_all') else []:
                if 'wp-content/uploads' in im.get('src',''): cur['img'].append(im['src'])
    if cur: qs.append(cur)
    good=[];matches=[]
    for q in qs:
        if not q['opts'] or not q['correct']:
            skipped.append(q['q'][:90]); q['match']=True; matches.append(q); continue
        good.append(q)
    for q in matches:
        pass
    out[key]={'title':title,'total':len(qs),'questions':good,'skipped':skipped,'matches':matches}
    print(key,title[:80],len(qs),len(good),'skipped',len(skipped))
    for x in skipped[:3]: print('   SKIP',x)
    print('   with img:',sum(1 for q in good if q['img']))
json.dump(out,open('/Users/darn/cyber-quiz/tools/parsed.json','w'),ensure_ascii=False,indent=1)
