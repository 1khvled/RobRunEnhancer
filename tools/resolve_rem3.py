import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def b(i):
    t=new.get(i)
    if not t: return None
    return f"#{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} offs={[hex(f[0]) for f in t['fields']][:10]}"
print("1) fzy 6552 full offsets/types:")
t=new[6552]
print("  ", [(hex(f[0]), f[1]) for f in t['fields']])
print("   props:", t['props'])
print("2) new classes p9 & 25<=fields<=33:")
for i,x in new.items():
    if len(x['props'])==9 and 25<=len(x['fields'])<=33: print("  ", b(i))
print("3) new classes containing nbc field:")
for i,x in new.items():
    for f in x['fields']:
        if f[1]=='nbc': print("  ", b(i), 'at', hex(f[0]))
print("4) BattleCameraModel cands (p7, f7-8, float@0x60):")
for i,x in new.items():
    offs=[f[0] for f in x['fields']]
    if len(x['props'])==7 and len(offs) in (7,8) and 0x60 in offs and any(f[1]=='float' and f[0]==0x60 for f in x['fields']): print("  ", b(i))
print("5) AimTargetModel cands (p5, f3, offs 0x10/0x14/0x18):")
for i,x in new.items():
    if len(x['props'])==5 and [f[0] for f in x['fields']]==[0x10,0x14,0x18]: print("  ", b(i), 'm', len(x['methods']))
print("6) BattleAimTargetUpdater cands (CinemachineBrain field anywhere, f8-12, p0):")
for i,x in new.items():
    if len(x['props'])==0 and 8<=len(x['fields'])<=12 and any(f[1]=='CinemachineBrain' for f in x['fields']):
        cb=[hex(f[0]) for f in x['fields'] if f[1]=='CinemachineBrain']
        print("  ", b(i), 'CB@', cb, 'types', [f[1] for f in x['fields']][:6])
print("7) Game cands (p5, m17, f>=20):")
for i,x in new.items():
    if len(x['props'])==5 and len(x['methods'])==17 and len(x['fields'])>=20: print("  ", b(i), x['props'][:3])
print("8) UnityEntry cands (p2, f2 offs 0x20/0x28, m6-12):")
for i,x in new.items():
    if len(x['props'])==2 and [f[0] for f in x['fields']]==[0x20,0x28] and 5<=len(x['methods'])<=12: print("  ", b(i), x['props'])
print("9) old lgg 3365 + nbc 3724 + lgf 3350 sanity:")
for i in (3365, 3724, 3350):
    x=new[i]; print("  ", b(i), '|', x['header'][:70])
