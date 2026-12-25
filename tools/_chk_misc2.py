import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for d,lbl,nm in [(new,'NEW','fk'),(new,'NEW','ncx'),(new,'NEW','sef'),(new,'NEW','acd'),(new,'NEW','arp'),(new,'NEW','nbg'),(new,'NEW','nwv'),(new,'NEW','svb'),(old,'OLD','Identified'),(new,'NEW','pkl'),(old,'OLD','UnityEntry'),(new,'NEW','nin'),(new,'NEW','nwz')]:
    t=find(d,nm)
    if not t: print(lbl,nm,'MISS'); continue
    print(lbl,nm,'base=',t.get('base'),'kind=',t.get('kind'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:10]])
for nm in ['ncx','sef','nbg','nin','nwz','fk']:
    t=find(new,nm); b=t.get('base') if t else None; depth=0
    while t and t.get('base') and depth<4:
        print('  chain',nm,'->',t['name'],'base=',t.get('base'),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:6]])
        t=find(new,t.get('base').split('.')[-1]); depth+=1
        if not t: break