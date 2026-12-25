import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def side(oi, ni, label, out):
    o=old[oi]; n=new[ni]
    print(f"\n==== {label}: OLD #{oi} {o['name']} f{len(o['fields'])} m{len(o['methods'])} p{len(o['props'])} vs NEW #{ni} {n['name']} f{len(n['fields'])} m{len(n['methods'])} p{len(n['props'])} ====", file=out)
    L=max(len(o['fields']),len(n['fields']))
    for k in range(L):
        a=o['fields'][k] if k<len(o['fields']) else None
        b=n['fields'][k] if k<len(n['fields']) else None
        sa=f"{hex(a['off']):>7} {a['type'][:30]:30} {a['name'][:26]:26}" if a else " "*66
        sb=f"{hex(b['off']):>7} {b['type'][:30]:30} {b['name'][:26]:26}" if b else ""
        print(f"[{k:3}] {sa} | {sb}", file=out)
out=open(root + r'\recon\pairs_full.txt','w',encoding='utf-8')
# check shapes first
for nm in ['yxt','yik','mwt','pzw','mhj','ymr','moc','mwg','uud']:
    for i,t in new.items():
        if t['name']==nm:
            print("NEW",nm,i,"f",len(t['fields']),"m",len(t['methods']),"p",len(t['props']),"base",t['base'], file=out)
side(5556, 6568, 'BattleModel', out)
side(4336, 4337, 'BattleCharacterModel', out)
side(3364, 3365, 'WorldEntitiesModel', out)
side(7965, 9782, 'BattleCameraModel', out)
side(7828, 9578, 'BattleAimTargetUpdater', out)
side(5536, 6539, 'AimTargetModel', out)
side(5553, 6564, 'BattleEntitiesUpdater', out)
side(5546, 6552, 'BattleEntitiesModel', out)
side(27640, 5648, 'UnityEntry', out)
out.close()
