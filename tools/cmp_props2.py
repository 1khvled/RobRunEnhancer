import pickle, re, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
o=old[5556]; n=new[6568]
nf={f['name']:f for f in n['fields']}
of={f['name']:f for f in o['fields']}
for k in range(138,158):
    op=o['props'][k]; np=n['props'][k]
    ofld=of.get('<'+op['name']+'>k__BackingField'); nfld=nf.get('<'+np['name']+'>k__BackingField')
    print(f"[{k:3}] OLD {op['type'][:34]:34} {op['name']:34} fld={hex(ofld['off']) if ofld else '-':>6} | NEW {np['type'][:20]:20} {np['name']} fld={hex(nfld['off']) if nfld else '-':>6} {nfld['name'] if nfld else ''}")
print("\nAll new fields of type fwu / fse / pzt / nbc in fzg:")
for f in n['fields']:
    if f['type'] in ('fwu','fse','pzt','nbc'): print(hex(f['off']),f['type'],f['name'])
print("new types muy, fse, fwu, nbc, pzt shapes:")
for nm in ['muy','pzt','nbc','fse','fwu']:
    ids=[i for i,t in new.items() if t['name']==nm]
    for i in ids: t=new[i]; print(nm,i,'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'base',t['base'],'first',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:6]])
