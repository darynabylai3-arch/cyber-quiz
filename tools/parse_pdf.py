import pymupdf,re,json,sys
d=pymupdf.open('/Users/darn/Downloads/Cybersecurity-Essentials-Final-prep.pdf')
STEM,OPT,OK=1118481,4473924,682797
L=[]
for pn,p in enumerate(d):
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            sp=l['spans'];t=''.join(s['text'] for s in sp).replace('\xa0',' ').strip()
            if not t or re.fullmatch(r'\d+ / \d+',t): continue
            L.append((sp[0]['font'],sp[0]['color'],t,pn))
head=re.compile(r'^(\d+)\.(\d+)(?:\.\d+)? .*Quiz$')
quizzes=[]
i=0
while i<len(L):
    f,c,t,pn=L[i]
    m=head.match(t)
    if m and 'Bold' in f:
        mod=int(m.group(1)); title=t
        j=i+1; qs=[];stem=[];opts=[];cor=[]
        def flush():
            global stem,opts,cor
            if stem and len(opts)>=2 and cor:
                qs.append({'q':' '.join(stem),'opts':opts[:],'correct':cor[:]})
            stem=[];opts=[];cor=[]
        while j<len(L):
            f,c,t,pn=L[j]
            if c not in (STEM,OPT,OK): break
            if re.match(r'^(Module \d+\.|Lab\b|\d+ (Check|Module))',t): break
            if c==OK or t.startswith('✓'):
                cor.append(len(opts)); opts.append(re.sub(r'^✓\s*','',t))
            elif c==OPT:
                opts.append(t)
            elif c==STEM:
                if opts: flush()
                stem.append(t)
            else:
                print('  unknown color',c,f,t[:50])
                if opts: flush()
                stem.append(t)
            j+=1
        flush()
        quizzes.append({'module':mod,'title':t if False else title,'questions':qs,'page':pn})
        i=j
    else: i+=1
json.dump(quizzes,open('tools/pdfquiz.json','w'),ensure_ascii=False,indent=1)
for q in quizzes: print(q['module'],q['title'][:70],len(q['questions']))
