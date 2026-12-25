import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def props(tbl,i,lim=260):
    t=tbl[i]; print(f"== #{i} {t['name']} props {len(t['props'])}")
    for k,p in enumerate(t['props'][:lim]): print(f'  p{k:3d} {p}')
props(old,5556); props(new,6568)
