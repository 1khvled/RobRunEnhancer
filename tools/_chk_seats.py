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
    for f in t['fields'][:20]: print('  ',hex(f['off']),f['type'][:55],f['name'])
for d,lbl,nms in [(old,'OLD',['VehicleSeatsModel','VehicleSeatData','ReferenceMapData<TKey, TValue>','BasePrimitiveData<T>','ReferenceData<T>','NullablePrimitiveData<T>','PrimitiveModel<T>','PrimitiveData<bool>']),
                  (new,'NEW',['nio','xof','arj<e, i>','art<e>','aae<e>','aro<e>','aan<e>','nfa<e>','arw','ard<e>'])]:
    for nm in nms: show(d,nm)
# enum names don't match due comma; search by prefix
for i,t in new.items():
    nm=t['name'].split('.')[-1]
    if nm.startswith('arj<') or nm.startswith('art<') or nm.startswith('aro<') or nm.startswith('aan<') or nm.startswith('aae<') or nm.startswith('ard<'):
        print('GEN',t['name'],'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:6]])