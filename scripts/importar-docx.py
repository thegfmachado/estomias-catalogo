import zipfile,sys,re,json,unicodedata,os
import xml.etree.ElementTree as ET
src,jsonpath,imgdir=sys.argv[1],sys.argv[2],sys.argv[3]
z=zipfile.ZipFile(src)
rmap={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A='{http://schemas.openxmlformats.org/drawingml/2006/main}blip'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
BRAND={'media/image3.jpeg':'Hollister','media/image30.jpeg':'Hollister','media/image32.jpeg':'Hollister',
       'media/image13.jpeg':'Coloplast','media/image23.png':'Convatec','media/image34.png':'3M'}
def paras(tc):
    out=[]
    for p in tc.iter(W+'p'):
        t=re.sub(r'\s+',' ',''.join(e.text or '' for e in p.iter(W+'t'))).strip()
        if t: out.append(t)
    return out
def imgs(tc): return [rmap[b.get(R)] for b in tc.iter(A)]
def clean(s): return re.sub(r'[;\s]+$','',s).strip()
def slug(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')[:60]
def tipo_ind(ps):
    tipo,ind,mode=[],[],None
    for p in ps:
        if p.lower().startswith('tipo:'): mode='t'; r=p[5:].strip(); r and tipo.append(r); continue
        if p.lower().startswith('indicação:'): mode='i'; r=p[10:].strip(); r and ind.append(r); continue
        (tipo if mode=='t' else ind).append(p)
    return clean(' '.join(tipo)), [clean(x) for x in ind if clean(x)]
def tasy(ps):
    kit={}
    for p in ps:
        m=re.match(r'(Placa|Bolsa Intestinal|Bolsa urin[aá]ria)\s*:?\s*(.*)',p,re.I)
        if m:
            k={'placa':'placa','bolsa intestinal':'bolsaIntestinal'}.get(m.group(1).lower(),'bolsaUrinaria')
            v=m.group(2).strip(' -')
            kit[k]=v or None
    if kit: return kit.get('placa'),kit
    return ' '.join(ps).strip(), None
CATS=['duas-pecas','duas-pecas','peca-unica','adjuvantes']
items=[];seen=set()
os.makedirs(imgdir,exist_ok=True)
body=ET.fromstring(z.read('word/document.xml')).find(W+'body')
for ti,tbl in enumerate(body.findall(W+'tbl')):
  cat=CATS[ti]
  for tr in tbl.iter(W+'tr'):
    tcs=tr.findall(W+'tc')
    if len(tcs)<6: continue
    first=paras(tcs[0])
    if not first or first[0] in ('NOME','MATERIAL'): continue
    nome=' '.join(first)
    it={'id':None,'categoria':cat,'nome':nome}
    if cat=='adjuvantes':
        it['marca']=BRAND[imgs(tcs[1])[0]]
        it['tipo']='Adjuvante'
        it['indicacoes']=[clean(' '.join(paras(tcs[2])))]
        it['caracteristicas']=[clean(x) for x in paras(tcs[3])]
        it['tamanho']=None; it['recorte']=None
        it['referencia']=' '.join(paras(tcs[4])); it['tasy']=' '.join(paras(tcs[5])); it['kit']=None
    else:
        it['tipo'],it['indicacoes']=tipo_ind(paras(tcs[1]))
        it['caracteristicas']=[clean(x) for x in paras(tcs[2])]
        tam=paras(tcs[3]); t=r=None
        for p in tam:
            if p.lower().startswith('tamanho'): t=p.split(':',1)[1].strip(' -') or None
            elif p.lower().startswith('área'): r=p.split(':',1)[1].strip(' -') or None
            elif p.strip('- '): r=p
        it['tamanho']=t; it['recorte']=r
        it['marca']=BRAND[imgs(tcs[4])[0]]
        it['referencia']=' '.join(paras(tcs[5]))
        it['tasy'],it['kit']=tasy(paras(tcs[6]))
    nm=slug(nome)
    if len(nm)>48: nm=nm[:48].rsplit('-',1)[0]
    base=nm+'-'+slug(it['referencia'].split('/')[0])
    it['id']=base
    it['imagens']=[]
    for n,m in enumerate(imgs(tcs[0])):
        ext=m.rsplit('.',1)[1]; fn=f"{base}-{n+1}.{ext}"
        open(f"{imgdir}/{fn}",'wb').write(z.read('word/'+m)); it['imagens'].append('/produtos/'+fn)
    items.append(it)
# Campos de filtro, definidos item a item na ordem do documento:
# (componente, base, efluente, flange)
I,U=['intestinal'],['urinaria']; IU=I+U
FACETS=[('placa','plana',IU,70),('placa','convexa',IU,70),('bolsa',None,I,70),
 ('placa','plana',IU,57),('placa','convexa',IU,57),('bolsa',None,I,57),('bolsa',None,U,57),
 ('placa','concava',I,70),('bolsa',None,I,70),('placa','plana',IU,60),('placa','convexa',IU,60),
 ('bolsa',None,I,60),('placa','convexa',U,50),
 ('peca-unica','plana',I,None),('peca-unica','plana',I,None),('peca-unica','convexa',U,None),
 ('peca-unica','plana',I,None),('peca-unica','plana',U,None)]+[('adjuvante',None,[],None)]*7
assert len(FACETS)==len(items),(len(FACETS),len(items))
LBL={'placa':'Placa','bolsa':'Bolsa','peca-unica':'Peça única','adjuvante':'Adjuvante'}
BLBL={'plana':'plana','convexa':'convexa','concava':'côncava'}
for it,(c,b,e,f) in zip(items,FACETS):
    it.update(componente=c,base=b,efluente=e,flange=f)
    if c!='adjuvante':
        parts=[LBL[c]]
        if c in('bolsa','peca-unica'): parts.append(' e '.join('intestinal' if x=='intestinal' else 'urinária' for x in e))
        if b and c!='bolsa': parts.append(BLBL[b])
        it['tipo']=' '.join(parts)
json.dump(items,open(jsonpath,'w'),ensure_ascii=False,indent=2)
print(len(items),'itens')
for i in items: print(i['id'],'|',i['tipo'])
