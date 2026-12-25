import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields']: print('  ',hex(f['off']),f['type'][:60],f['name'])
show(old,'BattleCharacterEntityView'); show(new,'wyf')
show(old,'CharacterTransformModel'); show(new,'nvp')
# old view anim type chain
t=find(old,'BattleCharacterEntityView')
for f in t['fields']:
    tn=f['type'].split('.')[-1]
    if tn and tn[0].islower() and tn not in ('int','float','bool'): pass