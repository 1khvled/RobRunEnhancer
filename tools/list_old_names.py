import pickle,collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
names=[l.strip() for l in open(root+r'\recon\names_used.txt',encoding='utf-8') if l.strip()]
def findall(tbl,nm):
    rs=[]
    for i,t in tbl.items():
        base=t['name'].split('.')[-1]
        if t['name']==nm or base==nm: rs.append((i,t))
    return rs
for nm in names:
    o=findall(old,nm); n=[x for x in findall(new,nm)]
    if o:
        for i,t in o:
            print(f"{nm:34s} OLD#{i:5d} kind={t['kind']:8s} base={t['base'][:28]:28s} f{len(t['fields']):3d} m{len(t['methods']):3d} p{len(t['props']):3d} name={t['name']} | same-new:{[j for j,_ in n]}")
    else:
        print(f"{nm:34s} NOT IN OLD (new exact: {[j for j,_ in n]})")
