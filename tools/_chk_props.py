import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for d,nm in [(old,'BattleCameraModel'),(new,'orq')]:
    t=find(d,nm)
    print('==',nm,'props=',str(t.get('props'))[:1500])
    print('methods=',str(t.get('methods'))[:1500])
    print('header=',t.get('header'))