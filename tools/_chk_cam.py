import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
print('OLD BattleCameraModel:'); t=find(old,'BattleCameraModel'); print(t['base'],len(t['fields'])); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('NEW orq:'); t=find(new,'orq'); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('OLD TimeModel:'); t=find(old,'TimeModel'); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('NEW pzt:'); t=find(new,'pzt'); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('OLD fzc rest:'); t=find(new,'fzc'); print([(k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields']) if k>=30])