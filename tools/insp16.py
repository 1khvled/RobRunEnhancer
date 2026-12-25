import pickle, collections, re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for kw in ['Dictionary','List','ReadOnly','HashSet','Func','Action','Primitive','Reference','Nullable','IEnumerable','String','Enum','KeyValuePair','Concurrent']:
    o=[(i,t['name']) for i,t in old.items() if kw in t['name']]
    n=[(i,t['name']) for i,t in new.items() if kw in t['name']]
    print(f"== {kw}: old {len(o)} new {len(n)}")
    print("  old:", o[:4])
    print("  new:", n[:6])
print('new sample types:')
for i in [1682,3365,3755,3724,10606,6692,7450,6552,6568,13086,3728,32258,1620,3546]:
    if i in new:
        t=new[i]; print(i,t['name'],t['kind'],'base=',t['base'],'ifaces=',t['ifaces'][:3],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), 'fieldtypes',[f['type'] for f in t['fields'][:6]])
