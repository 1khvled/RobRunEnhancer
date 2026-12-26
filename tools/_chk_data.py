import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, mid = pickle.load(open(root + r'\tools\types2.pkl','rb'))
new = pickle.load(open(root + r'\tools\types_new.pkl','rb'))
def find(T,name): return [(i,t) for i,t in T.items() if t['name']==name]
for nm,alias in [('IntData','arc'),('BoolData','arw'),('PrimitiveModel\x601','nfa\x601'),('ReferenceData\x601','aae\x601'),('ReadOnlyEnum\x601','ack\x601')]:
    for i,t in find(old,nm):
        print('OLD',nm,i,'kind',t.get('kind'),'base',t.get('base'),'fields',[(hex(f['off']),f['type']) for f in t['fields']],'props',[p.get('name') if isinstance(p,dict) else p for p in t.get('props',[])][:6])
    for i,t in mid.items():
        if t['name']==alias:
            print('MID',alias,i,'kind',t.get('kind'),'base',t.get('base'),'fields',[(hex(f['off']),f['type']) for f in t['fields']],'props',[p.get('name') if isinstance(p,dict) else p for p in t.get('props',[])][:6])
