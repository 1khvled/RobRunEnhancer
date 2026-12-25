import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for d,lbl,nm,offs in [(old,'OLD','BattleEntitiesUpdater',[0x18,0x48,0x70,0x110,0x118,0x120]),(new,'NEW','fzc',[0x18,0x48,0x118,0x120,0x158])]:
    t=find(d,nm); print('==',lbl,nm)
    for f in t['fields']:
        if f['off'] in offs: print('  ',hex(f['off']),f['type'][:70],f['name'])
for d,lbl,nm,offs in [(old,'OLD','BattleModel',[0x38,0x90,0x198,0x248,0x358,0x4a0,0x4d0,0x518,0x630]),(new,'NEW','fzg',[0x38,0x180,0x198,0x248,0x358,0x4a0,0x4d0,0x518,0x540,0x650])]:
    t=find(d,nm); print('==',lbl,nm)
    for f in t['fields']:
        if f['off'] in offs: print('  ',hex(f['off']),f['type'][:70],f['name'])
# what is fxm base? what are aliases?
for nm in ['fxm','mwt','pzt']:
    t=find(new,nm); print('NEW',nm,'base=',t.get('base'),'nf=',len(t['fields']),'first=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:4]])