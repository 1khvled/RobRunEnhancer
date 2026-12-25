import pickle, collections, bisect, re, os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list); new_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name']].append(i)
for i,t in new.items(): new_by[t['name']].append(i)
# candidate anchors: unique simple name + same kind
pairs=[]
for nm,ois in old_by.items():
    if len(ois)==1 and len(new_by.get(nm,[]))==1:
        oi=ois[0]; ni=new_by[nm][0]
        if old[oi]['kind']==new[ni]['kind']:
            pairs.append((oi,ni,nm))
pairs.sort()
# LIS by ni (strict increasing) O(n log n)
import bisect as bs
tails=[]; tail_idx=[]; prev=[-1]*len(pairs)
for k,(oi,ni,nm) in enumerate(pairs):
    j=bs.bisect_left(tails,ni)
    if j==len(tails):
        tails.append(ni); tail_idx.append(k)
    else:
        tails[j]=ni; tail_idx[j]=k
    prev[k]=tail_idx[j-1] if j>0 else -1
# reconstruct
lis=[]; k=tail_idx[-1]
while k!=-1:
    lis.append(pairs[k]); k=prev[k]
lis.reverse()
print('pairs',len(pairs),'LIS anchors',len(lis),'old max',max(old),'new max',max(new))
# macros classes
src=root+r'\vendor\RobRunExternal\src\overlay'
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src,fn),encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((m.group(1),int(m.group(2),16),m.group(3)))
classes={}
for nm,val,com in macros:
    parts=com.split('.')
    cls=parts[-2] if len(parts)>=2 else parts[-1]
    classes.setdefault(cls,[]).append((nm,val,parts[-1]))
def lis_anchor_around(oi):
    idx=bs.bisect_left([a[0] for a in lis],oi)
    lo=lis[idx-1] if idx>0 else None
    hi=lis[idx] if idx<len(lis) else None
    return lo,hi
for cls in sorted(classes):
    ois=old_by.get(cls,[])
    print('\n### %s  old idxs %s  macros %d'%(cls,ois,len(classes[cls])))
    for oi in ois:
        t=old[oi]
        print('  OLD #%d %s %s f%d m%d p%d base=%s'%(oi,t['name'],t['kind'],len(t['fields']),len(t['methods']),len(t['props']),t['base'][:30]))
        lo,hi=lis_anchor_around(oi)
        if lo: print('    lo anchor OLD#%d -> NEW#%d %s'%(lo[0],lo[1],lo[2]))
        if hi: print('    hi anchor OLD#%d -> NEW#%d %s'%(hi[0],hi[1],hi[2]))
        # expected shift interpolate
        if lo and hi and hi[0]>lo[0]:
            est=round(lo[1]+(hi[1]-lo[1])*(oi-lo[0])/(hi[0]-lo[0]))
        elif lo: est=lo[1]+(oi-lo[0])
        elif hi: est=hi[1]-(hi[0]-oi)
        else: est=oi
        print('    est new idx ~%d'%est)
        # candidates in range [lo.ni-2, hi.ni+2] with shape similarity (exact f,m,p or f+m close)
        a=lo[1]-2 if lo else 1; b=hi[1]+2 if hi else max(new)
        cands=[]
        for ni in range(max(0,a),min(max(new),b)+1):
            if ni not in new: continue
            nt=new[ni]
            if nt['kind']!=t['kind']: continue
            score=abs(len(nt['fields'])-len(t['fields']))+abs(len(nt['methods'])-len(t['methods']))*0.3+abs(len(nt['props'])-len(t['props']))*0.3
            if (len(nt['fields'])==len(t['fields']) and abs(len(nt['methods'])-len(t['methods']))<=3 and abs(len(nt['props'])-len(t['props']))<=2) or score<=6:
                # offset sequence similarity if same field count
                same=0; maxsame=0
                if len(nt['fields'])==len(t['fields']):
                    same=sum(1 for x,y in zip(t['fields'],nt['fields']) if x['off']==y['off'])
                    maxsame=len(t['fields'])
                cands.append((abs(ni-est),ni,nt,len(nt['fields']),len(nt['methods']),len(nt['props']),same,maxsame,score))
        cands.sort()
        for _,ni,nt,nf,nm2,np2,same,ms,score in cands[:8]:
            print('      NEW#%d %s f%d m%d p%d base=%s%s'%(ni,nt['name'],nf,nm2,np2,nt['base'][:20], (' offmatch=%d/%d'%(same,ms)) if ms else ''))
