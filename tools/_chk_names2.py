import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def names(d): return set(t['name'].split('.')[-1] for t in d.values())
on=names(old); nn=names(new)
for x in ['Dictionary<TKey,TValue>','List<T>','ConcurrentDictionary<TKey,TValue>','Func<T>','ReadOnly.Dictionary<TKey,TValue>','Enum<T>','ReferenceData<T>','ReferenceMapData<TKey,TValue>','PrimitiveModel<T>','Node[]','Tables']: print('FW',x,'old',x in on,'new',x in nn)
print('OLD exact:')
for n in sorted(on):
    if any(k in n for k in ('CommonData','PrivateData','PublicData','SlotData','EntityIdData','ClientCharacter','PhysicsLinkedList','PhysicsShapeLinkedList','VoiceChat','BoolData','IntData')) and 'DisplayClass' not in n: print('  ',n)
print('NEW has:', [n for n in sorted(nn) if n in set(['zcd','ipa','iy<T>','arw','arc','xpz','xpe','xxc','xxh','xxg','acw<T>','aae<T>','arj<TKey,TValue>','nfa<T>','laa<T>','loo<T>','lah','fwu','mas','fww','ppi','CommonData','PrivateData','PublicData'])])
print('NEW names matching zcd/ipa/iy:', [n for n in sorted(nn) if n.split('<')[0] in ('zcd','ipa','iy')][:20])
print('NEW names with PhysicsLinkedList:', [n for n in sorted(nn) if 'PhysicsLinkedList' in n][:20])