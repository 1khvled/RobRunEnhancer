import pickle, json
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
print("pkl lens", len(old), len(new))
k = next(iter(old)); print("old sample keys:", old[k].keys())
print("old sample:", {kk: (str(vv)[:200]) for kk,vv in old[k].items()})
# inspect old 7965 full
print("OLD 7965 full:", {kk: str(vv)[:900] for kk,vv in old[7965].items()})
print("NEW 9782 full:", {kk: str(vv)[:900] for kk,vv in new[9782].items()})
