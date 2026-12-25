import pickle, re
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def byname(idx): return old[idx]
def show(t, fields=True, methods=False, props=False):
    print(f"#{t['idx']} {t['name']} ns={t['ns']} kind={t['kind']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} header={t['header']}")
    if fields:
        for f in t['fields']: print('   ', hex(f[0]), f[1], f[2])
    if props: print('    props:', t['props'])
    if methods:
        for r,mn,ps,raw in t['methods']: print('    m:', r, mn, ps)
for i in (7828, 5849, 5850):
    show(old[i], props=True, methods=False)
# search old physics classes by name
for i,t in old.items():
    nm=t['name'].split('.')[-1]
    if nm in ('PhysicsLinkedListData','PhysicsShapeLinkedListData','PhysicsShapesData','PhysicsStaticShapesData','PhysicsRegularGridData','PhysicsData','PhysicsSceneModel'):
        show(t)
