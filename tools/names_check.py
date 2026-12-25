import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
names=[l.split()[0] for l in open(root+r'\recon\names_used.txt')]
for nm in names:
    o=[f'{i}({t["name"]})' for i,t in old.items() if t['name']==nm]
    n=[f'{i}({t["name"]})' for i,t in new.items() if t['name']==nm]
    print(f'{nm:38s} OLD[{len(o)}] {o[:4]}  NEW[{len(n)}] {n[:4]}')