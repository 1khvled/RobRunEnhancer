import re
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
sec=''
for ln in open(root + r'\recon\pairs_full.txt', encoding='utf-8'):
    if ln.startswith('===='): sec=ln.strip(); print('\n'+sec[:100]); continue
    m=re.match(r'\[(\s*\d+)\]\s+(0x[0-9a-f]+)\s+(.*?)\s+\|\s+(0x[0-9a-f]+)\s+(.*)', ln)
    if not m: continue
    k,oa,orest,ob,nrest=m.groups()
    if oa!=ob:
        print(f"  [{k.strip():>3}] OFF DIFF old {oa} new {ob} | {orest[:62]} | {nrest[:60]}")
