import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def cmp(oi, ni, offs=None, limit=40):
    o=old[oi]; n=new[ni]
    of={f['off']:f for f in o['fields']}; nf={f['off']:f for f in n['fields']}
    print(f"=== OLD #{oi} {o['name']} vs NEW #{ni} {n['name']} ===")
    keys = offs if offs else sorted(set(of)|set(nf))
    for k in keys[:limit]:
        a=of.get(k); b=nf.get(k)
        print(f"  {hex(k):>6} | OLD {a['type'][:34]:34} {a['name'][:24]:24} | NEW {b['type'][:30]:30} {b['name'][:20] if b else ''}")
cmp(4336, 4337, [0x38,0x40,0x48,0x58,0x60,0x70,0x138,0x150,0x160,0x1C8,0x1E0,0x1F0,0x258,0x260,0x70], 20)
print()
cmp(5556, 6568, [0x10,0x18,0x30,0x38,0x40,0x48,0x50,0x90,0x98,0xa0,0xa8,0xb8,0xc0,0x198,0x1a0,0x1b0,0x358,0x400,0x4d0,0x540,0x550,0x630,0x700,0x710,0x720], 30)
print()
# value-type fields of old BattleModel vs new fzg
def vals(tbl,i):
    return [(hex(f['off']), f['type']) for f in tbl[i]['fields'] if f['type'] in ('int','float','bool','long','byte','short','double','Vector3','Quaternion','Vector2','uint','ulong','ushort','sbyte','char')]
print("OLD BattleModel value fields:", vals(old,5556)[:60])
print("NEW fzg value fields:", vals(new,6568)[:60])
