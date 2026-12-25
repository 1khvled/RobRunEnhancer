import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
new_by=collections.defaultdict(list)
for i,t in new.items(): new_by[t['name']].append(i)
new_shape=collections.defaultdict(list)
for i,t in new.items():
    if t['kind'] in ('class','struct','enum','interface'):
        new_shape[(len(t['fields']),len(t['methods']),len(t['props']),t['kind'])].append(i)
def base_bare(t):
    return t['base'].split('.')[-1].split('<')[0]
def candidates(nm):
    out=[]
    for oi in old_by.get(nm,[]):
        ot=old[oi]
        sh=(len(ot['fields']),len(ot['methods']),len(ot['props']),ot['kind'])
        cs=new_shape.get(sh,[])
        out.append((oi,sh,cs))
    return out
o=old[5556]; n=new[6568]
print("fzg fields vs old BattleModel field type candidates (non-generic exact names):")
for k,(of,nf) in enumerate(zip(o['fields'],n['fields'])):
    if k>=70: break
    ot=of['type']; bare=ot.split('.')[-1]
    if '<' in bare or bare in ('int','bool','float','string'): continue
    cs=candidates(bare)
    desc=''
    for oi,sh,ids in cs:
        names=[new[i]['name'] for i in ids[:6]]
        mark='MATCH' if nf['type'] in names else ''
        desc+=f" old#{oi} {sh[:3]} -> {names} {mark};"
    print(f"[{k:3}] {hex(of['off'])} OLD {ot[:32]:32} NEW {nf['type']:8} |{desc}")
print("\nsearch fzg-like old/new shapes f201 m201 p200:")
for tbl,label in ((old,'OLD'),(new,'NEW')):
    print(label,[(i,t['name']) for i,t in tbl.items() if len(t['fields'])==201 and len(t['methods'])==201 and len(t['props'])==200])
print("\nnew muy/seg raw shapes:")
for nm in ['muy','seg','qfa','zbp']:
    for i in new_by.get(nm,[]):
        t=new[i]; print(nm,i,t['kind'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'base',t['base'],'first',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:4]],'props',[(p['type'],p['name']) for p in t['props'][:3]])
print("\nold NPC etc shape check:")
for nm in ['RegionUserBattleRoomModel','BattleConnectionModel','IRobberLocationEventModels','LocationSafeDoorModel','RealmVersion','PlayerRotationInputModel','PlayerMovementInputModel','BattleInputModel']:
    for oi in old_by.get(nm,[]): print('OLD',nm,oi,'f',len(old[oi]['fields']),'m',len(old[oi]['methods']),'p',len(old[oi]['props']),old[oi]['kind'])
