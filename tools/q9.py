import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
s=open(root+r'\vendor\robrun-external-reader\dump\dump.cs',encoding='utf-8',errors='replace').read()
def findallcls(pat,limit=20):
    for m in re.finditer(r'\n([^\n]*?(?:class|struct|interface) [^\n]*?'+pat+r'[^\n]*// TypeDefIndex: (\d+))', s):
        print(m.group(2), m.group(1).strip()[:160])
print('=== old generic bits ===')
for p in ['IPrimitiveData','PrimitiveData','NullablePrimitiveData','ReferenceData','PrimitiveModel','ReferenceMapData','BoolData','IntData','BattleEntityIdData','IPrimitiveModel','Enum<','ReadOnlyEnum']:
    print('--',p); findallcls(p,60)
