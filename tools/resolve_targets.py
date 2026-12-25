import pickle, collections, bisect, re, sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
BT=chr(96)
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list); new_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name']].append(i)
for i,t in new.items(): new_by[t['name']].append(i)
pairs=[]
for nm,ois in old_by.items():
    if nm in ('Node',): continue
    if len(ois)==1 and len(new_by.get(nm,[]))==1:
        oi=ois[0]; ni=new_by[nm][0]
        if old[oi]['kind']==new[ni]['kind'] and len(old[oi]['fields'])==len(new[ni]['fields']): pairs.append((oi,ni))
pairs.sort()
tails=[]; tail_idx=[]; prev=[-1]*len(pairs)
for k,(oi,ni) in enumerate(pairs):
    j=bisect.bisect_left(tails,ni)
    if j==len(tails): tails.append(ni); tail_idx.append(k)
    else: tails[j]=ni; tail_idx[j]=k
    prev[k]=tail_idx[j-1] if j>0 else -1
lis=[]; k=tail_idx[-1] if tail_idx else -1
while k!=-1: lis.append(pairs[k]); k=prev[k]
lis.reverse(); lis_old=[a for a,b in lis]
print('anchors',len(lis),'pairs',len(pairs))
def est_new(oi):
    idx=bisect.bisect_left(lis_old,oi)
    lo=lis[idx-1] if idx>0 else None; hi=lis[idx] if idx<len(lis) else None
    if lo and hi and hi[0]>lo[0]: return round(lo[1]+(hi[1]-lo[1])*(oi-lo[0])/(hi[0]-lo[0]))
    if lo: return lo[1]+(oi-lo[0])
    if hi: return hi[1]-(hi[0]-oi)
    return oi
def short(t): return t.split('.')[-1]
def gen_base(s):
    return re.split(r'[<'+BT+']',s)[0]
names=[l.strip() for l in open(root+r'\recon\names_used.txt',encoding='utf-8') if l.strip()]
targets=[]
for nm in names:
    cand=[]
    st=gen_base(nm)
    for i,t in old.items():
        sb=short(t['name'])
        if t['name']==nm or sb==nm or sb.startswith(nm+'<') or gen_base(sb)==st and (BT in nm or '<' in sb):
            cand.append(i)
    targets.append((nm,cand))
only=set(sys.argv[1:])
for nm,idxs in targets:
    if only and nm not in only: continue
    if not idxs: print('\n###',nm,'NO OLD'); continue
    for oi in idxs:
        ot=old[oi]; est=est_new(oi)
        print(f"\n### {nm} OLD#{oi} {ot['name']} kind={ot['kind']} base={ot['base']} f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} est={est}")
        for k,f in enumerate(ot['fields'][:10]): print(f"    of +0x{f['off']:x} {f['type'][:38]:38s} {f['name'][:30]}")
        win=25 if est>20000 else 12
        cs=[]
        for ni in range(est-win,est+win+1):
            nt=new.get(ni)
            if not nt or nt['kind']!=ot['kind']: continue
            fd=abs(len(nt['fields'])-len(ot['fields'])); md=abs(len(nt['methods'])-len(ot['methods']))
            s=fd*12+min(md,80)*0.5
            ob=gen_base(short(ot['base'])); nb=gen_base(short(nt['base']))
            if ob and ob==nb: s-=8
            offs_o={f['off'] for f in ot['fields']}; offs_n={f['off'] for f in nt['fields']}
            if ot['fields']: s-= 6*len(offs_o & offs_n)/len(offs_o)
            cs.append((s,ni,nt))
        cs.sort(key=lambda x:x[0])
        for s,ni,nt in cs[:5]:
            print(f"  -> NEW#{ni} {nt['name']} base={nt['base']} f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} score={s:.1f} fields: " + ', '.join(f"+0x{f['off']:x}:{f['type'][:18]}" for f in nt['fields'][:5]))
