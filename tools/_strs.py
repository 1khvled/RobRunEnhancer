import re,glob,os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
names={}
for p in glob.glob(root+r'\*.c')+glob.glob(root+r'\*.h'):
    s=open(p,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'"([A-Za-z_][A-Za-z0-9_`.<>,]*(?:\.[A-Za-z_][A-Za-z0-9_`.<>,]*)?)"', s):
        t=m.group(1)
        if any(k in t for k in ('Battle','Model','Data','View','Description','Dictionary','List','Enum','Func','Node','Tables','String','SetNow','Transform','Brain','Physics','Door','Hide','Loot','Car','Heli','Slot','Vehicle','World','Entity','Inventory','UnityEntry','Game','Character','Aim','Weapon','Seat','Role','Time','Position','Interact','Bool','Reference','Primitive','Closure','DisplayClass','Cinemachine')):
            names.setdefault(t,[]).append(os.path.basename(p))
for t in sorted(names): print(t, '|', ','.join(sorted(set(names[t]))))