import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def names(d): return sorted(set(t['name'].split('.')[-1] for t in d.values()))
nn=names(new)
print([n for n in nn if n.split('<')[0] in ('acw','ack','aae','aro','art','arj','nfa','nfc','ard','laa','loo','lah','iy','zcd','ipa')])
# find types whose base/name hints at old ones
for nm in ['acw','aae','arj','nfa','laa','loo']:
    for i,t in new.items():
        if t['name'].split('.')[-1].split('<')[0]==nm: print(nm, t['name'], 'base=',t.get('base'), 'fields=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:5]])