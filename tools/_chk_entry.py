import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def refs(d,nm,target):
    t=find(d,nm); print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields']:
        if f['type'].split('.')[-1].split('<')[0]==target: print('  ref',hex(f['off']),f['type'],f['name'])
refs(old,'Game','GameModel'); refs(new,'yiu','yim')
refs(old,'GameModel','BattleModel'); refs(new,'yim','fzg')
refs(new,'yim','fzg'); refs(new,'yiu','yim')
# show tail fields of yiu and yim
for d,nm in [(new,'yiu'),(new,'yim')]:
    t=find(d,nm); print('ALL',nm)
    for f in t['fields']: print('  ',hex(f['off']),f['type'][:60],f['name'])
print('OLD yiu field count',len(find(old,'Game')['fields']))
for f in find(old,'Game')['fields']:
    if 'GameModel' in f['type'] or f['off']>=0xc0: print('  O',hex(f['off']),f['type'][:60],f['name'])