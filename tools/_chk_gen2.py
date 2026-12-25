import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
import re
def hits(d,pat):
    out=[]
    for i,t in d.items():
        if re.search(pat,t['name']): out.append((i,t))
    return out
for d,label,pat in [(old,'OLD',r'^(PrimitiveModel|PrimitiveData|BoolData|IntData|Enum|ReferenceData|ReferenceMapData|IPrimitiveData|IPrimitiveModel)'),(new,'NEW',r'^(aan|nfa|nfc|ard|arp|art|aae|arj|acw|ack|arw|arc|arx)')]:
    print('#####',label)
    for i,t in hits(d,pat)[:80]:
        print(i,t['name'],'base=',t['base'],'kind=',t.get('kind'),'nf=',len(t['fields']),'f=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:4]])