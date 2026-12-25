import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
o=old[5556]; n=new[6568]
of={f['name']:f for f in o['fields']}; nf={f['name']:f for f in n['fields']}
def off(tbl,fields,prop):
    # find backing field by exact or prefix (for explicit fields maybe property name equals field sans _)
    for cand in ('<'+prop+'>k__BackingField',):
        if cand in fields: return hex(fields[cand]['off']), fields[cand]['type']
    return '-',''
print("OLD propidx/off/type  vs NEW propidx/off/type")
for k in range(200):
    op=o['props'][k]; np=n['props'][k]
    oo,ot=off(old,of,op['name']); no,nt=off(new,nf,np['name'])
    if k>=130 or (oo!=no and k<130):
        print(f"[{k:3}] O {oo:>6} {ot[:28]:28} {op['name'][:28]:28} | N {no:>6} {nt[:16]:16} {np['name']}")
print("unmatched old props:",sum(1 for p in o['props'] if '<'+p['name']+'>k__BackingField' not in of))
print("unmatched new props:",sum(1 for p in n['props'] if '<'+p['name']+'>k__BackingField' not in nf))
