import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def byname(tbl,nm):
    for i,t in tbl.items():
        if t['name']==nm: return i,t
    return None,None
def cmp(onm,nnm):
    oi,ot=byname(old,onm); ni,nt=byname(new,nnm)
    print(f"\n===== {onm}(#{oi}) -> {nnm}(#{ni}) old f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} | new f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} base {ot['base']}->{nt['base']}")
    n=max(len(ot['fields']),len(nt['fields']))
    for k in range(n):
        of=ot['fields'][k] if k<len(ot['fields']) else None
        nf=nt['fields'][k] if k<len(nt['fields']) else None
        l=f"f{k:3d} " + (f"+0x{of['off']:<3x} {of['type'][:36]:36s} {of['name'][:38]:38s}" if of else ' '*82)
        r=f" | " + (f"+0x{nf['off']:<3x} {nf['type'][:32]:32s} {nf['name'][:34]}" if nf else '')
        if of and nf and of['off']==nf['off'] and of['type']==nf['type']:
            # still print all for small classes
            pass
        print(l+r)
for a,b in [('BattleEntitiesUpdater','fzc'),('BattleAimTargetUpdater','ood'),('BattleCameraModel','orq'),('BattleEntitiesModel','fzy'),('AimTargetModel','fir'),('Game','yiu'),('GameModel','yim')]:
    cmp(a,b)
