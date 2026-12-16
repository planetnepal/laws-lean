import json,re,os,subprocess,sys
ROOT=str(__import__('pathlib').Path(__file__).resolve().parents[4])  # repo root
OUT=sys.argv[1]
def load(p): return [json.loads(l) for l in open(os.path.join(ROOT,p))]
C_NE='data/corpus/np/constitution/constitution-of-nepal-2072/ne.jsonl'
C_EN='data/corpus/np/constitution/constitution-of-nepal-2072/en.jsonl'
specs={
 'C1':[(C_NE,r'^(art57|art58|sch[5-9])(\.|$)',C_EN)],
 'C2':[('data/corpus/np/acts/local-government-operation-act-2074/ne.jsonl',r'^s11(\.|$)',None)],
 'F1':[('data/corpus/np/acts/np-igfa-2074/ne.jsonl',r'^(s5|s6|s6a|s7|sch4)(\.|$)',None)],
 'F2':[('data/corpus/np/acts/np-income-tax-act-2058/ne.fy2082-83.jsonl',r'^sch1\.1(\.|$)',None),
       ('data/corpus/np/acts/np-income-tax-act-2058/ne.fy2083-84.jsonl',r'^sch1\.1(\.|$)',None)],
}
for slice_,lst in specs.items():
    d=os.path.join(OUT,slice_); os.makedirs(os.path.join(d,'pages'),exist_ok=True)
    recs=[]; pages={}
    for path,pat,enpath in lst:
        en={r['id']:r for r in load(enpath)} if enpath else {}
        for r in load(path):
            if not re.match(pat,r['id']): continue
            e=en.get(r['id'])
            recs.append({'file':os.path.basename(path),'id':r['id'],'level':r['level'],'parent':r['parent'],
              'number':r['number'],'heading':r['heading'],'text':r['text'],'text_quality':r['text_quality'],
              'text_normalised':r.get('text_normalised'),'source':r['source'],'version':r['version'],
              'en_lawcommission':(e['text'] if e else None),'en_heading':(e['heading'] if e else None),
              'en_source':(e['source'] if e else None)})
            src=r['source']['file']
            if src.endswith('.pdf'):
                m=re.match(r'p\.(\d+)',r['source']['locator'])
                if m:
                    p=int(m.group(1)); pages.setdefault(src,set()).update({p,p+1})
    with open(os.path.join(d,'clauses.jsonl'),'w') as f:
        for r in recs: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    for src,ps in pages.items():
        tag=os.path.basename(os.path.dirname(src))+'__'+os.path.basename(src)[:-4]
        for p in sorted(ps):
            outp=os.path.join(d,'pages',f'{tag}-p{p:03d}')
            subprocess.run(['pdftopng','-q','-r','110','-f',str(p),'-l',str(p),os.path.join(ROOT,src),outp],check=True,timeout=60)
    print(slice_,len(recs),'clauses',{k:sorted(v) for k,v in pages.items()})
