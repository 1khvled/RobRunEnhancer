import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
t=find(old,'WeaponModel'); print('keys',list(t.keys()))
# print all types whose base or fields mention IInventoryItemModel / nkf
for d,lbl,tok in [(old,'OLD','IInventoryItemModel'),(new,'NEW','nkf')]:
    for i,t in d.items():
        txt=str(t.get('base',''))+' '+str(t.get('interfaces',''))+' '+' '.join(f['type'] for f in t['fields'])
        if tok in txt.split() or tok in txt:
            if t['name'].split('.')[-1]!=tok:
                print(lbl,t['name'],'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:8]])