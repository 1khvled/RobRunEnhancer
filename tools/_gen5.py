import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def findpre(d,pre):
    out=[]
    for i,t in d.items():
        b=t['name'].split('.')[-1]
        if b.startswith(pre+'<') or b.startswith(pre+chr(96)): out.append((i,t))
    return out
for d,tag,pre in [(old,'OLD','ReferenceMapData'),(old,'OLD','Enum'),(old,'OLD','PhysicsShapeLinkedListData'),(old,'OLD','PhysicsLinkedListData'),(old,'OLD','BasePrimitiveData'),(old,'OLD','PrimitiveData'),(new,'NEW','arj'),(new,'NEW','acw'),(new,'NEW','ack'),(new,'NEW','laa'),(new,'NEW','loo'),(new,'NEW','aro')]:
    for i,t in findpre(d,pre)[:3]:
        print(tag,pre,i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:30],f['name']) for f in t['fields'][:6]])