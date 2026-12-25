import pickle, re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
o=old[5556]; n=new[6568]
print("OLD props count",len(o['props']),"NEW",len(n['props']))
for k in [0,1,2,5,6,7,10,20,50,100,140,144,145,146,147,148,149,150,151,152,155,160,165,166,167,168,175,180,190,195,196,197,198,199]:
    op=o['props'][k] if k<len(o['props']) else None
    np=n['props'][k] if k<len(n['props']) else None
    print(f"[{k:3}] OLD {op['type'][:38]:38} {op['name']:38} | NEW {np['type'][:28]:28} {np['name']}")
print("\nOLD fields 195-200:",[(i,hex(f['off']),f['type'],f['name']) for i,f in enumerate(o['fields']) if i>=193])
print("NEW fields 195-200:",[(i,hex(f['off']),f['type'],f['name']) for i,f in enumerate(n['fields']) if i>=193])
