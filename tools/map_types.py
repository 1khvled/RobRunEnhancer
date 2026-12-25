import re, json, collections
old = r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\robrun-external-reader\dump\dump.cs'
new = r'C:\Users\Abdelli\Projects\RobRunEnhancer\dump_new\dump.cs'
def parse(path):
    types = {}  # index -> (name, kind)
    cur = None
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.match(r'^(?:public|private|internal|protected)?\s*(?:sealed\s+|abstract\s+|static\s+)?(class|struct|enum|interface)\s+([^\s:{]+).*// TypeDefIndex:\s*(\d+)', line)
            if m:
                idx = int(m.group(3))
                types[idx] = (m.group(2), m.group(1), line.strip()[:120])
    return types
o = parse(old); n = parse(new)
print('old types', len(o), 'max', max(o))
print('new types', len(n), 'max', max(n))
# compare indices range
common = sorted(set(o) & set(n))
print('common', len(common), 'oldonly', len(set(o)-set(n)), 'newonly', len(set(n)-set(o)))
# check for known old classes: their name and index, and new at same index / nearby
for name in ['BattleCharacterModel','BattleCharacterCameraModel','WorldModel','WorldEntitiesModel','BattleCameraModel','CharacterTransformModel','PlayerBattleModel','HealthModel','BattleEntitiesModel','BattleModel','GameModel','Game','UnityEntry']:
    for idx,(nm,kind,line) in o.items():
        if nm == name or nm.endswith('.'+name):
            print(f'OLD {nm} idx={idx} kind={kind} -> NEW same={n.get(idx, ("MISSING",))[0]} +1={n.get(idx+1, ("MISSING",))[0]} +2={n.get(idx+2, ("MISSING",))[0]}')
            break
    else:
        print('OLD', name, 'not found as class')
