import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
s=open(root+r'\vendor\robrun-external-reader\dump\dump.cs',encoding='utf-8',errors='replace').read()
ms=[m.start() for m in re.finditer(r'class BattleEntitiesModel\b',s)]
print(ms)
for st in ms[:2]:
    j=s.rfind('\n',0,st); print(s[j:j+5500]); print('-----')
