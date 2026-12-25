import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for lbl,p in [('OLD',root+r'\vendor\robrun-external-reader\dump\dump.cs'),('NEW',root+r'\dump_new\dump.cs')]:
    s=open(p,encoding='utf-8',errors='replace').read()
    print('===',lbl,len(s))
    pats=[r'class PhysicsLinkedListData\b',r'class PhysicsShapeLinkedListData\b',r'class Tables\b',r'class Node\b',r'struct Node\b',r'class ReferenceData\b',r'class PrimitiveModel\b',r'class ConcurrentDictionary\b',r'class Dictionary\b',r'class List\b',r'struct Node\b']
    for pat in pats:
        ms=list(re.finditer(pat,s))
        print(pat, len(ms))
        for m in ms[:4]:
            j=s.rfind('\n',0,m.start())+1; k=s.find('\n',m.start()); print('   ',s[j:k].strip()[:160])
