import pickle, difflib
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))

def brief(i, tab):
    t = tab.get(i)
    if not t: return None
    offs = [hex(f[0]) for f in t['fields']]
    return f"#{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} offs={offs[:10]}"

targets = {
 'AimTargetModel':5536, 'BattleCameraModel':7965, 'BattleEntitiesModel':5546,
 'BattleAimTargetUpdater':7828, 'Game':27672, 'GameModel':27673, 'UnityEntry':27640,
 'VoiceChatBattleParticipantModel':5849, 'VoiceChatBattleRoomModel':5850, 'TimeModel':28466,
 'VoiceChatParticipantsModel':13235,
}
print("=== OLD TARGET DETAILS ===")
for nm, oi in targets.items():
    t = old[oi]
    print(nm, f"old#{oi} ns={t['ns']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    for f in t['fields'][:12]:
        print("   ", hex(f[0]), f[1], f[2], "|", f[3][:70])
    if t['props']: print("    props:", t['props'][:12])

# Compute delta using matching blocks of a simplified signature (field count + method count) is noisy; use existing align approach:
def tok(t):
    if not t: return 'MISSING'
    return f"{len(t['fields'])}:{tuple(f[0] for f in t['fields'])}:{len(t['props'])}"
maxo, maxn = max(old), max(new)
ol = [tok(old.get(i)) for i in range(maxo+1)]
nl = [tok(new.get(i)) for i in range(maxn+1)]
sm = difflib.SequenceMatcher(None, ol, nl, autojunk=False)
blocks = [b for b in sm.get_matching_blocks() if b.size >= 2]
print("blocks", len(blocks))

def guess_new(oi):
    # find nearest block before and after
    before = None; after = None
    for b in blocks:
        if b.a + b.size - 1 <= oi:
            if before is None or b.a > before.a: before = b
        if b.a >= oi:
            if after is None or b.a < after.a: after = b
    cands = set()
    if before: cands.add(oi + (before.b - before.a))
    if after: cands.add(oi + (after.b - after.a))
    if before and after:
        d1 = before.b - before.a; d2 = after.b - after.a
        for d in range(min(d1,d2)-2, max(d1,d2)+3):
            cands.add(oi + d)
    return sorted(cands), (before, after)

print("\n=== CANDIDATES ===")
for nm, oi in targets.items():
    if oi not in old: continue
    cands, (before, after) = guess_new(oi)
    print(f"--- {nm} old#{oi} before={before and (before.a,before.b,before.size)} after={after and (after.a,after.b,after.size)}")
    ot = old[oi]
    for c in cands[:24]:
        if c in new:
            nt = new[c]
            if abs(len(nt['fields'])-len(ot['fields'])) <= 6:
                print("  ", brief(c, new))
