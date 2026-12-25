import pickle, re, collections, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
old_bare = set(t['name'].split('.')[-1] for t in old.values()) | set(t['name'] for t in old.values())
new_bare = set(t['name'].split('.')[-1] for t in new.values()) | set(t['name'] for t in new.values())
def split_top(s):
    parts=[]; depth=0; cur=''
    for ch in s:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth=max(0,depth-1)
        if ch==',' and depth==0: parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    return parts
PRIM = set('void bool byte sbyte short ushort int uint long ulong float double char string object decimal'.split())
def canon(t, side_set=None):
    t = t.strip()
    if not t: return '?'
    arr=''
    while t.endswith('[]'): arr+='[]'; t=t[:-5].strip()
    m = re.match(r'^([A-Za-z0-9_.$]+)<(.*)>$', t)
    if m:
        nm = m.group(1).split('.')[-1]; args = split_top(m.group(2))
        nl = len(args)
        if nm in ('Nullable',):
            return 'Nullable<' + canon(args[0]) + '>' + arr
        base = nm if (nm in old_bare and nm in new_bare) else 'G'
        inner = ','.join(sorted(canon(a) for a in args))
        return base + '<' + str(nl) + ':' + inner + '>' + arr
    nm = t.split('.')[-1]
    if nm in PRIM: return nm + arr
    if nm in old_bare and nm in new_bare: return '=' + nm + arr
    return '?' + arr
def meth_key(m):
    return (canon(m['ret']), tuple(canon(p) for p in m['params']), 'S' if m['static'] else 'I')
new_cache = {}
for i,t in new.items():
    inst=[f for f in t['fields'] if not f['static']]; stat=[f for f in t['fields'] if f['static']]
    new_cache[i] = (t, [canon(f['type']) for f in inst], [canon(f['type']) for f in stat], collections.Counter(meth_key(m) for m in t['methods']), len(t['props']))
def old_fp(i):
    t=old[i]
    inst=[f for f in t['fields'] if not f['static']]; stat=[f for f in t['fields'] if f['static']]
    return (t, [canon(f['type']) for f in inst], [canon(f['type']) for f in stat], collections.Counter(meth_key(m) for m in t['methods']), len(t['props']))
def sim(o, n):
    to, oi, os_, om, op = o; tn, ni, ns_, nm, np = n
    sc = 0.0
    inter = sum((om & nm).values()); tot = sum(om.values()) + sum(nm.values())
    if tot: sc += 40.0 * (2*inter/tot)
    if oi and ni:
        same = sum(1 for a,b in zip(oi,ni) if a==b and a not in ('?',))
        sc += 25.0 * same / max(len(oi), len(ni))
        co=collections.Counter(oi); cn=collections.Counter(ni)
        sc += 15.0 * sum((co & cn).values()) / max(len(oi), len(ni))
    if len(oi)==len(ni): sc += 6
    if op==np: sc += 8
    return sc
targets = ["BattleCameraModel","AimTargetModel","BattleAimTargetUpdater","BattleEntitiesModel","Game","GameModel","UnityEntry","VoiceChatBattleParticipantModel","VoiceChatBattleRoomModel","VoiceChatRoomModel","VoiceChatRoomParticipantModel","BattleEntitiesUpdater","BattleModel","TimeModel","HitBoxesModel","PlayerRotationInputModel","RaycastModel","WeaponViewDescriptions","BattleCharacterSlotsModel","WorldEntitiesModel","BattleCharacterModel"]
old_by = collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
out = open(root + r'\recon\match2.txt','w',encoding='utf-8')
for nm in targets:
    for oi in old_by.get(nm, []):
        ofp = old_fp(oi)
        scored = []
        for ni, nfp in new_cache.items():
            s = sim(ofp, nfp)
            scored.append((s, ni))
        scored.sort(reverse=True)
        print(f"\n### OLD {nm} #{oi} f{len(old[oi]['fields'])} m{len(old[oi]['methods'])} p{len(old[oi]['props'])}", file=out)
        for s, ni in scored[:5]:
            t=new[ni]
            print(f"   {s:6.2f} NEW #{ni} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']}", file=out)
            if s > scored[0][0] - 8:
                sigs = collections.Counter(meth_key(m) for m in t['methods'])
                print("        m:", ', '.join(f"{k[0][:16]}({'|'.join(x[:14] for x in k[1])})" for k in sigs)[:700], file=out)
        om = collections.Counter(meth_key(m) for m in old[oi]['methods'])
        print("   OLD m:", ', '.join(f"{k[0][:16]}({'|'.join(x[:14] for x in k[1])})" for k in om)[:800], file=out)
out.close()
print("done")
