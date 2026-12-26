import re,os,collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
ov=root+r'\vendor\RobRunExternal\src\overlay'
src=''
for fn in os.listdir(ov):
    if fn.endswith(('.c','.h')):
        src+=open(os.path.join(ov,fn),encoding='utf-8',errors='replace').read()+'\n'
# names used in class checks
used=collections.Counter()
for m in re.finditer(r'(?:u_is|class_named|resolve_class|resolve_camera_class|resolve_world_class|find_names|collect_hits)\(\s*[^,()]+,\s*"([A-Za-z0-9_\x60.]+)"', src):
    used[m.group(1)]+=1
for m in re.finditer(r'(?:resolve_class|resolve_camera_class|resolve_world_class|collect_hits|find_names)\(\s*"([A-Za-z0-9_\x60.]+)"', src):
    used[m.group(1)]+=1
# alias table
al=dict(re.findall(r'\{\s*"([^"]+)",\s*"([^"]+)"\s*\}', open(ov+r'\rr_unity.c',encoding='utf-8',errors='replace').read()))
M={'pkl':'vtt','yiu':'ago','yim':'agk','fzg':'zdd','fzy':'zxl','fzc':'zxq','ood':'kuc','orq':'kjt','sqq':'ilb','nbc':'yop','lgg':'eqj','lgf':'eqv','ssf':'iii','nrv':'ycq','nhc':'ymh','sip':'igd','sef':'isy','sya':'ilk','ncc':'ywm','nwy':'yhy','nim':'ygh','nkd':'ywl','nqz':'yzq','nvf':'ydv','nvp':'ydi','svx':'idd','ncx':'ycd','nrq':'yjx','nef':'ysv','xxr':'bbp','xxc':'bbh','xxh':'bbw','xxg':'bbc','xpe':'bbf','sfh':'izw','sfg':'izc','sfk':'izn','svj':'idv','vzd':'dxl','xof':'bki','nct':'ycr','fir':'zgf','nhb':'yma','wyf':'hzm','irf':'gfi','nio':'ygr','dfc':'urb','trh':'nma','lpd':'evl','vee':'xqf','vno':'dyz','zcm':'xcu','zct':'xcr','nwv':'ynq','nwx':'yhd','zcv':'xwq','zcn':'xcg','pzt':'vxo','nbg':'yof','lup':'epy','luc':'epp','lot':'ekr','ljj':'erv','lhd':'emo','xpz':'bbm','ppi':'vbm','mas':'tqq','lah':'ejf'}
print('--- names used in class checks:')
for n,c in sorted(used.items()):
    rt=al.get(n,n)
    print('  %-38s x%-3d runtime=%-8s new=%s'%(n,c,rt,M.get(rt,'???')))
print('--- aliases not mapped:')
for clean,rt in al.items():
    if rt not in M: print('  %-36s old=%s'%(clean,rt))
# check for old runtime names hardcoded in source strings
print('--- old runtime names appearing as string literals in source:')
for oldrt in al.values():
    if re.search(r'"'+re.escape(oldrt)+r'"', src):
        print('  literal',oldrt)
