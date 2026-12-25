import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for d,lbl in [(old,'OLD'),(new,'NEW')]:
    for i,t in d.items():
        nm=t['name'].split('.')[-1]
        if nm in ('nfa<e>','nfc<e>','ard<e>','aae<e>','aro<e>','art<e>','acw<e>','aan<e>','arj<e, i>','arx','arw','arc') or nm.startswith(('PrimitiveModel','IPrimitiveModel','IPrimitiveData','BasePrimitiveData','ReferenceData','NullablePrimitive','PrimitiveData','Enum<','ReadOnlyEnum','ReferenceMapData')):
            print(lbl,'NAME=',t['name'],'kind=',t.get('kind'),'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:8]])