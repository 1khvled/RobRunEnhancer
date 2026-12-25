import pickle, collections, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
oldn = collections.defaultdict(list); newn = collections.defaultdict(list)
for i,t in old.items(): oldn[t['name'].split('.')[-1]].append(i)
for i,t in new.items(): newn[t['name']].append(i)
def show(tbl, i, maxf=60, maxm=60):
    t = tbl.get(i)
    if not t: print(f"  #{i} MISSING"); return
    print(f"{'OLD' if tbl is old else 'NEW'} #{i} {t['name']} ns='{t['ns']}' kind={t['kind']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base='{t['base']}' ifaces={t['ifaces']}")
    print("   F: " + "; ".join(f"{hex(f['off'])}:{f['type'][:44]} {f['name']}{' [static]' if f['static'] else ''}" for f in t['fields'][:maxf]))
    if len(t['fields'])>maxf: print("   ... f", len(t['fields']))
    print("   P: " + "; ".join(f"{p['type'][:30]} {p['name']}" for p in t['props'][:25]))
    print("   M: " + "; ".join(f"{m['ret'][:24]} {m['name']}({', '.join(x[:20] for x in m['params'])}){' [S]' if m['static'] else ''}" for m in t['methods'][:maxm]))
    if len(t['methods'])>maxm: print("   ... m", len(t['methods']))
out = open(root + r'\recon\insp8.txt','w',encoding='utf-8')
import contextlib
with contextlib.redirect_stdout(out):
    print("======== OLD ========")
    for nm in ["Game","GameModel","UnityEntry","VoiceChatBattleParticipantModel","VoiceChatBattleRoomModel","VoiceChatRoomModel","VoiceChatRoomParticipantModel","VoiceChatParticipantsModel","AimTargetModel"]:
        print(f"\n--- old {nm} {oldn.get(nm)}")
        for i in oldn.get(nm, []): show(old, i)
    print("\n======== NEW ========")
    for nm in ["yiu","yim","yik","owf","pkl","mgu","mtw","fwu","maf","maj","ksm","ylf","wxn","fir","mas","orq"]:
        print(f"\n--- new {nm} {newn.get(nm)}")
        for i in newn.get(nm, []): show(new, i)
out.close()
print("written", out)
