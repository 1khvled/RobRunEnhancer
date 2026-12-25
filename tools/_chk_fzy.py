import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,allf=True,need=None):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']),'kind=',t.get('kind'))
    for f in t['fields']:
        if need is None or any(s in f['type'] or s in f['name'] for s in need):
            print('  ',hex(f['off']),f['type'][:58],f['name'])
    if not allf: pass
show(old,'BattleModel',need=['BattleEntities','Camera','TimeModel','AimTarget','PlayerBattle','Slots','WorldEntities','VoiceChat'])
show(new,'fzg',need=['fzy','orq','pzt','fir','nbc','sfg','lgg','fwu'])
print('--- ALL fzy')
show(new,'fzy')
print('--- OLD BattleEntitiesModel')
show(old,'BattleEntitiesModel')
# what is mwt?
show(new,'mwt')
show(old,'PlayerBattleModel')
# old PlayerBattleModel field used?