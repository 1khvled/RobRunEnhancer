import pickle, re, collections, os, glob
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
BT = chr(96)
def norm_head(n):
    if '<' not in n: return n
    head = n[:n.index('<')]; rest = n[n.index('<')+1:]
    if rest.endswith('>'): rest = rest[:-1]
    depth=0; ar=1
    for ch in rest:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth-=1
        elif ch==',' and depth==0: ar+=1
    return head + BT + str(ar)
def norm(n):
    b = n.split('.')[-1]
    if '<' in b: return norm_head(b)
    return b
def split_generic(s):
    if '<' not in s: return s, []
    head = s[:s.index('<')]; rest = s[s.index('<')+1:]
    if rest.endswith('>'): rest = rest[:-1]
    parts=[]; depth=0; cur=''
    for ch in rest:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth-=1
        if ch==',' and depth==0: parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    return head, parts
oi = {}; ni = {}
for i,t in old.items(): oi.setdefault(norm(t['name']), []).append((i,t))
for i,t in new.items(): ni.setdefault(norm(t['name']), []).append((i,t))

src = open(root + r'\tools\audit_all.py', encoding='utf-8').read()
a0 = src.index('alias = {'); a1 = src.index('\n}', a0)
alias = eval(src[a0+8:a1+2])
alias.update({
 'ClientCharacterSlotsModel':'ppi','CarDescription':'vgs','HelicopterDescription':'vzr',
 'LookDirectionModel':'nwq','SkeletonModel':'nnd','VehicleTransformModel':'nin','IInventoryItemModel':'nkf',
 'ICharacterSlotsModel':'svs',
 'IPrimitiveData'+BT+'1':'ard'+BT+'1','IPrimitiveModel'+BT+'1':'nfc'+BT+'1',
})
print('known aliases', len(alias))

def get_new(an):
    for j,u in ni.get(norm(an), []):
        if u['name'].split('.')[-1] == an: return j,u
    return None,None

FRAMER = {'object','ValueType','Enum','MonoBehaviour','Behaviour','Component','Object','ScriptableObject','UIBehaviour'}
for rnd in range(6):
    added = []
    for i,t in old.items():
        nm = t['name'].split('.')[-1]
        if nm not in alias: continue
        j, nt = get_new(alias[nm])
        if nt is None: continue
        ob = (t.get('base') or '').split('.')[-1]; nb = (nt.get('base') or '').split('.')[-1]
        if not ob or not nb: continue
        if '<' in ob or '<' in nb: continue
        if ob in FRAMER: continue
        if ob not in alias and ni.get(nb) and oi.get(ob):
            added.append((ob, nb, nm))
    did=False
    for ob, nb, why in added:
        if ob not in alias:
            alias[ob] = nb; print('DERIVED', ob, '->', nb, 'via base of', why); did=True
    if not did: break

src_dir = root + r'\vendor\RobRunExternal\src\overlay'
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src_dir,fn),encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((m.group(1), int(m.group(2),16), m.group(3)))
used=set()
for fn in glob.glob(src_dir+r'\*.c'):
    t=open(fn,encoding='utf-8',errors='replace').read()
    used |= set(re.findall(r'\bRR_(?:OFF|SF)_[A-Z0-9_]+\b', t))

def map_t(t):
    t=t.strip()
    if t.endswith('[]'): return map_t(t[:-2]) + '[]'
    head, args = split_generic(t)
    key = head + BT + str(len(args)) if args else head
    if key in alias and args:
        mapped = alias[key]
        if BT in mapped:
            base = mapped.split(BT)[0]
            return base + '<' + ', '.join(map_t(a) for a in args) + '>'
        return mapped
    if head in alias: return alias[head] + ('<' + ', '.join(map_t(a) for a in args) + '>' if args else '')
    if args: return head + '<' + ', '.join(map_t(a) for a in args) + '>'
    return t

bycls=collections.defaultdict(list)
for nm,val,com in macros:
    if nm not in used: continue
    parts=com.split('.')
    bycls[parts[-2]].append((nm,val,parts[-1]))
BUILT = {'int','float','bool','string','long','byte','short','uint','ulong','Vector3','Quaternion','Vector2','GameObject','Transform','double','char'}
unres=collections.Counter()
for cls in sorted(bycls):
    ot = next((t for j,t in oi.get(cls, []) if t['name'].split('.')[-1]==cls), None)
    if not ot: print('NO OLD CLASS', cls); continue
    for nm,val,fld in bycls[cls]:
        of = next((f for f in ot['fields'] if f['name']==fld or f['name']=='<'+fld+'>k__BackingField'), None)
        if not of:
            # try case-insensitive/contains
            c2 = [f for f in ot['fields'] if fld.lower() in f['name'].lower()]
            if c2: of = c2[0]; print('FUZZY', cls, fld, '->', of['name'])
            else: print('NO OLDFIELD', cls, fld); continue
        head, args = split_generic(of['type'])
        key = head + BT + str(len(args)) if args else head
        if head not in alias and key not in alias and head not in BUILT:
            unres[(of['type'], cls, nm)] += 1
print('UNRESOLVED old field types for used macros:')
for (t,cls,nm) in sorted(unres):
    h,args = split_generic(t)
    oi_list = oi.get(h, [])
    print(' ', t, ' <- ', cls, nm, ' old#', [j for j,_ in oi_list][:4], [ (u['kind'], u.get('base')) for _,u in oi_list][:2])

print()
print('=== TYPE MULTISET CHECK ===')
for cls in sorted(set(list(bycls.keys()))):
    ot = next((t for j,t in oi.get(cls, []) if t['name'].split('.')[-1]==cls), None)
    an = alias.get(cls); nt = get_new(an)[1] if an else None
    if not (ot and nt): continue
    from collections import Counter
    om = Counter(map_t(f['type']) for f in ot['fields'])
    nmult = Counter(map_t(f['type']) for f in nt['fields'])
    if om != nmult:
        print(' DIFF', cls, '->', an)
        print('   only old:', dict(om - nmult))
        print('   only new:', dict(nmult - om))
print()
print('=== FIELD MAPPING WITH EXTENDED ALIASES ===')
for cls in sorted(bycls):
    ot = next((t for j,t in oi.get(cls, []) if t['name'].split('.')[-1]==cls), None)
    an = alias.get(cls)
    nt = get_new(an)[1] if an else None
    print('\n### %s -> %s f%d' % (cls, an, len(nt['fields']) if nt else -1))
    for nm,val,fld in bycls[cls]:
        of = next((f for f in ot['fields'] if f['name']==fld or f['name']=='<'+fld+'>k__BackingField'), None)
        if not of:
            c2 = [f for f in ot['fields'] if fld.lower() in f['name'].lower()]
            if c2: of = c2[0]
        if not nt: print('  %-28s no new class' % nm); continue
        if not of: print('  %-28s OLDFIELD %s NOT FOUND' % (nm, fld)); continue
        exp = map_t(of['type'])
        cands = [(k,f) for k,f in enumerate(nt['fields']) if map_t(f['type'])==exp or f['type']==exp]
        if len(cands)==1:
            k,f = cands[0]; print('  %-28s %-30s UNIQUE new f%-3d +0x%-4x %s' % (nm, of['type']+'->'+exp, k, f['off'], f['name']))
        elif len(cands)==0:
            print('  %-28s %-30s NO CAND (exp %s)' % (nm, of['type'], exp))
        else:
            print('  %-28s %-30s %d CANDS %s' % (nm, of['type'], len(cands), [(k,hex(f['off'])) for k,f in cands]))