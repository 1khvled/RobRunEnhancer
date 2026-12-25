import pickle, collections, bisect, re, sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list); new_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name']].append(i)
for i,t in new.items(): new_by[t['name']].append(i)
pairs=[]
for nm,ois in old_by.items():
    if len(ois)==1 and len(new_by.get(nm,[]))==1:
        oi=ois[0]; ni=new_by[nm][0]
        if old[oi]['kind']==new[ni]['kind']: pairs.append((oi,ni))
pairs.sort()
tails=[]; tail_idx=[]; prev=[-1]*len(pairs)
for k,(oi,ni) in enumerate(pairs):
    j=bisect.bisect_left(tails,ni)
    if j==len(tails): tails.append(ni); tail_idx.append(k)
    else: tails[j]=ni; tail_idx[j]=k
    prev[k]=tail_idx[j-1] if j>0 else -1
lis=[]; k=tail_idx[-1]
while k!=-1: lis.append(pairs[k]); k=prev[k]
lis.reverse()
lis_old=[a for a,b in lis]
def est_new(oi):
    idx=bisect.bisect_left(lis_old,oi)
    lo=lis[idx-1] if idx>0 else None; hi=lis[idx] if idx<len(lis) else None
    if lo and hi and hi[0]>lo[0]: return round(lo[1]+(hi[1]-lo[1])*(oi-lo[0])/(hi[0]-lo[0])),lo,hi
    if lo: return lo[1]+(oi-lo[0]),lo,hi
    if hi: return hi[1]-(hi[0]-oi),hi,hi
    return oi,None,None
def norm_type(ty):
    ty=ty.split('.')[-1]
    m=re.match(r'([A-Za-z0-9_\x60]+)',ty)
    base=m.group(1) if m else ty
    keep={'int','bool','float','long','short','byte','uint','ulong','double','string','Vector2','Vector3','Vector4','Quaternion','Color','Nullable','List','Dictionary','HashSet','ReadOnly','ConcurrentDictionary','IReadOnlyList','IReadOnlyDictionary','ValueTuple','KeyValuePair','Func','Action'}
    if base in keep: return ty.split('<')[0]
    if base.startswith('ard') or base.startswith('nfc'): return base[:3]
    return '?'
def score(ot,nt):
    s=0
    s+=abs(len(ot['fields'])-len(nt['fields']))*10
    s+=abs(len(ot['props'])-len(nt['props']))*3
    s+=min(abs(len(ot['methods'])-len(nt['methods']))*1.5,50)
    offs_o=[f['off'] for f in ot['fields']]; offs_n=[f['off'] for f in nt['fields']]
    if offs_o==offs_n: s-=15
    common=len(set(offs_o)&set(offs_n)); s-=common*2
    for a,b in zip(ot['fields'],nt['fields']):
        na,nb=norm_type(a['type']),norm_type(b['type'])
        if na==nb and na!='?': s-=3
    return s
def find(name, window=60):
    oi_list=old_by.get(name,[])
    if not oi_list:
        oi_list=[i for i,t in old.items() if t['name'].split('.')[-1]==name]
    for oi in oi_list:
        ot=old[oi]; est,lo,hi=est_new(oi)
        print(f"### OLD #{oi} {ot['name']} kind={ot['kind']} base={ot['base']} f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} est={est}")
        for f in ot['fields'][:12]: print(f"   old f +0x{f['off']:x} {f['type']} {f['name']}")
        cands=[]
        for ni in range(est-window,est+window+1):
            nt=new.get(ni)
            if not nt: continue
            if nt['kind']!=ot['kind']: continue
            s=score(ot,nt)
            cands.append((s,ni,nt))
        cands.sort(key=lambda x:x[0])
        for s,ni,nt in cands[:8]:
            print(f"   -> NEW #{ni} {nt['name']} kind={nt['kind']} base={nt['base']} f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} score={s:.1f}")
            for f in nt['fields'][:6]: print(f"        +0x{f['off']:x} {f['type']} {f['name']}")
if __name__=='__main__':
    for a in sys.argv[1:]: find(a)
