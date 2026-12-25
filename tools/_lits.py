import re, os
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
bt = chr(96)
for fn in ['rr_game.c','rr_hiding.c','rr_los.c','rr_esp.c','rr_unity.c','rr_packet.c','rr_mem.c']:
    p=os.path.join(root,fn)
    if not os.path.exists(p): continue
    s=open(p,encoding='utf-8',errors='replace').read()
    lits=[]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', s):
        q=m.group(1).replace(chr(92)+bt, bt)
        if re.match(r'^[A-Za-z_][A-Za-z0-9_'+bt+r'\.<>\[\]]*$', q) and not q.endswith(('.ini','.dll','.exe','.log','.txt','.json')):
            lits.append(q)
    print('===',fn,'===')
    print(', '.join(sorted(set(lits), key=str.lower)))
