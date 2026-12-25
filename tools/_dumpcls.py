import pickle, sys, re, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
BT=chr(96)
def norm_head(n):
    if '<' not in n: return n
    head=n[:n.index('<')]; rest=n[n.index('<')+1:]
    if rest.endswith('>'): rest=rest[:-1]
    depth=0; ar=1
    for ch in rest:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth-=1
        elif ch==',' and depth==0: ar+=1
    return head+BT+str(ar)
def norm(n):
    b=n.split('.')[-1]
    return norm_head(b) if '<' in b else b
src=open(root+r'\tools\audit_all.py',encoding='utf-8').read()
a0=src.index('alias = {'); a1=src.index('\n}',a0)
alias=eval(src[a0+8:a1+2])
alias.update({'ClientCharacterSlotsModel':'ppi','CarDescription':'vgs','HelicopterDescription':'vzr','LookDirectionModel':'nwq','SkeletonModel':'nnd','VehicleTransformModel':'nin','IInventoryItemModel':'nkf','ICharacterSlotsModel':'svs','IPrimitiveData'+BT+'1':'ard'+BT+'1','IPrimitiveModel'+BT+'1':'nfc'+BT+'1','IEntityModel':'tzv','VehicleTypeDescription':'zly','BattleEntityIdData':'xpz'})
oi={}; ni={}
for i,t in old.items(): oi.setdefault(norm(t['name']),[]).append((i,t))
for i,t in new.items(): ni.setdefault(norm(t['name']),[]).append((i,t))
def get_new(an):
    for j,u in ni.get(norm(an),[]):
        if u['name'].split('.')[-1]==an: return j,u
    return None,None
FRAMER={'object','ValueType','Enum','MonoBehaviour','Behaviour','Component','Object','ScriptableObject','UIBehaviour'}
for rnd in range(6):
    added=[]
    for i,t in old.items():
        nm=t['name'].split('.')[-1]
        if nm not in alias: continue
        j,nt=get_new(alias[nm])
        if nt is None: continue
        ob=(t.get('base') or '').split('.')[-1]; nb=(nt.get('base') or '').split('.')[-1]
        if not ob or not nb or '<' in ob or '<' in nb or ob in FRAMER: continue
        if ob not in alias and ni.get(nb) and oi.get(ob): added.append((ob,nb,nm))
    did=False
    for ob,nb,why in added:
        if ob not in alias: alias[ob]=nb; did=True
    if not did: break
def split_generic(s):
    if '<' not in s: return s, []
    head=s[:s.index('<')]; rest=s[s.index('<')+1:]
    if rest.endswith('>'): rest=rest[:-1]
    parts=[]; depth=0; cur=''
    for ch in rest:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth-=1
        if ch==',' and depth==0: parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    return head,parts
def map_t(t):
    t=t.strip()
    if t.endswith('[]'): return map_t(t[:-2])+'[]'
    head,args=split_generic(t)
    key=head+BT+str(len(args)) if args else head
    if key in alias and args:
        mapped=alias[key]
        if BT in mapped:
            base=mapped.split(BT)[0]
            return base+'<'+', '.join(map_t(a) for a in args)+'>'
        return mapped
    if head in alias: return alias[head]+('<'+', '.join(map_t(a) for a in args)+'>' if args else '')
    if args: return head+'<'+', '.join(map_t(a) for a in args)+'>'
    return t
def find_old(cls):
    for j,t in oi.get(cls,[]):
        if t['name'].split('.')[-1]==cls: return j,t
    return None,None
for cls in sys.argv[1:]:
    oi0,ot=find_old(cls)
    an=alias.get(cls)
    ni0,nt=get_new(an) if an else (None,None)
    print('========== %s -> %s (%s -> %s) f%d -> f%d' % (cls, an, oi0, ni0, len(ot['fields']) if ot else -1, len(nt['fields']) if nt else -1))
    if ot:
        print(' OLD fields:')
        for k,f in enumerate(ot['fields']): print('  o%3d %-7s %-40s %s' % (k, hex(f['off']), f['type'][:40], f['name']))
    if nt:
        print(' NEW fields:')
        for k,f in enumerate(nt['fields']): print('  n%3d %-7s %-40s %-24s (oldtype %s)' % (k, hex(f['off']), f['type'][:40], f['name'], map_t(f['type'])))
        if not ot:
            pass
    if ot and nt:
        print(' ALIASED TYPE COMPARE:')
        # pair by offset sequence check
        same = len(ot['fields'])==len(nt['fields']) and all(ot['fields'][k]['off']==nt['fields'][k]['off'] and map_t(ot['fields'][k]['type'])==map_t(nt['fields'][k]['type']) for k in range(len(ot['fields'])))
        print('   same order+offsets with aliased types:', same)
        # match each old field by mapped type if unique
        om=collections.defaultdict(list)
        for k,f in enumerate(ot['fields']): om[map_t(f['type'])].append((k,f))
        nm=collections.defaultdict(list)
        for k,f in enumerate(nt['fields']): nm[map_t(f['type'])].append((k,f))
        for k,f in enumerate(ot['fields']):
            mt=map_t(f['type']); cands=nm.get(mt,[])
            if len(cands)==1: print('   MAP old %-34s @0x%-4x %-38s -> new n%d @0x%-4x %s' % (f['name'], f['off'], mt[:38], cands[0][0], cands[0][1]['off'], cands[0][1]['name']))
            elif len(cands)==0: print('   MISS old %-34s @0x%-4x type %s' % (f['name'], f['off'], mt))
            else: print('   MULTI old %-34s @0x%-4x type %s -> %s' % (f['name'], f['off'], mt, [(k2,hex(f2['off'])) for k2,f2 in cands]))