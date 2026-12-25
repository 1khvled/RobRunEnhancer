import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,lim=60):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields'][:lim]: print('  ',hex(f['off']),f['type'][:55],f['name'])
show(old,'CharacterAnimationView'); show(new,'wyx')
show(old,'HumanoidHeadView',30); 
# search old classes fields named like head/torso view in CharacterAnimationView types
t=find(old,'CharacterAnimationView')
for f in t['fields'][:12]:
    tn=f['type'].split('.')[-1]
    x=find(old,tn)
    if x: print('OLD TYPE',tn,[(hex(g['off']),g['type'],g['name']) for g in x['fields'][:15]])
for nm in ['lal','wxp','lai']:
    pass
t=find(new,'wyx')
for f in t['fields'][:15]:
    tn=f['type'].split('.')[-1]
    x=find(new,tn)
    if x: print('NEW TYPE',tn,[(hex(g['off']),g['type'],g['name']) for g in x['fields'][:15]])