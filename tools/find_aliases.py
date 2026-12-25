import pickle, sys, re, collections, bisect
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl', 'rb'))
def norm(n):
    b = n.split('.')[-1]
    if '<' in b and b.endswith('>'):
        head = b[:b.index('<')]
        depth=0; ar=1
        for ch in b[b.index('<')+1:-1]:
            if ch in '<([': depth+=1
            elif ch in '>)]': depth-=1
            elif ch==',' and depth==0: ar+=1
        return head + '`' + str(ar)
    return b
ob = collections.defaultdict(list); nb = collections.defaultdict(list)
for i,t in old.items(): ob[norm(t['name'])].append((i,t))
for i,t in new.items(): nb[norm(t['name'])].append((i,t))
# anchors: same normalized name, same kind, same field count
pairs=[]
for nm, ois in ob.items():
    if nm in ('Node',): continue
    if len(ois)==1 and len(nb.get(nm,[]))==1:
        oi,ot=ois[0]; ni,nt=nb[nm][0]
        if ot['kind']==nt['kind'] and len(ot['fields'])==len(nt['fields']): pairs.append((oi,ni))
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
def est_new(oi):
    idx=bisect.bisect_left(lis_old,oi)
    lo=lis[idx-1] if idx>0 else None; hi=lis[idx] if idx<len(lis) else None
    if lo and hi and hi[0]>lo[0]: return round(lo[1]+(hi[1]-lo[1])*(oi-lo[0])/(hi[0]-lo[0]))
    if lo: return lo[1]+(oi-lo[0])
    if hi: return hi[1]-(hi[0]-oi)
    return oi
VALS=set('int uint long ulong short ushort byte sbyte float double bool char string Vector2 Vector3 Vector4 Quaternion Color Rect Matrix4x4 Vector2Int Vector3Int IntPtr UIntPtr'.split())
def pat(t):
    return [f['type'].split('.')[-1].split('<')[0].strip() if f['type'].split('.')[-1].split('<')[0].strip() in VALS else 'R' for f in t['fields']]
def patsim(a,b):
    n=min(len(a),len(b))
    return sum(1 for i in range(n) if a[i]==b[i])/n if n else 0.0
def cands(oldname, top=10, window=400):
    rs = ob.get(oldname) or []
    if not rs: print('OLD NOT FOUND', oldname); return
    for oi, ot in rs:
        est=est_new(oi)
        print(f"=== {oldname} OLD#{oi} {ot['name']} kind={ot['kind']} base={ot['base']} f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} est={est}")
        ofs={f['off'] for f in ot['fields']}; op=pat(ot); cs=[]
        for ni, nt in new.items():
            if nt['kind']!=ot['kind']: continue
            fd=abs(len(nt['fields'])-len(ot['fields'])); md=abs(len(nt['methods'])-len(ot['methods'])); pd=abs(len(nt['props'])-len(ot['props']))
            if fd>6 or pd>6: continue
            nfs={f['off'] for f in nt['fields']}
            ov= len(ofs & nfs)/max(1,len(ofs)) if ofs else 1.0
            ps=patsim(op, pat(nt))
            prox=abs(ni-est); ppen=0 if prox<=window else (prox-window)*0.05
            s = fd*14 + min(md,100)*0.35 + pd*8 - ov*55 - ps*35 + ppen
            cs.append((s,ni,nt,fd,md,pd,ov,ps,prox))
        cs.sort(key=lambda x:x[0])
        for s,ni,nt,fd,md,pd,ov,ps,prox in cs[:top]:
            print(f"   score={s:7.1f} prox={prox:5d} NEW#{ni} {nt['name']:26s} f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} base={nt['base'][:20]:20s} dF={fd} dM={md} dP={pd} offov={ov:.2f} pat={ps:.2f}")
if __name__ == '__main__':
    for n in sys.argv[1:]: cands(n)
