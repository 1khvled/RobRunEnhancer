import re, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
def parse(path):
    types = {}
    cur = None
    section = None
    ns = ''
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.match(r'^// Namespace: (.*)$', line)
            if m:
                ns = m.group(1).strip()
                continue
            m = re.match(r'^(?:public|private|internal|protected)?\s*(?:sealed\s+|abstract\s+|static\s+)?(class|struct|enum|interface)\s+([^\s:{]+).*// TypeDefIndex:\s*(\d+)', line)
            if m:
                kind, name, idx = m.group(1), m.group(2), int(m.group(3))
                cur = {'idx': idx, 'name': name, 'kind': kind, 'ns': ns, 'header': line.strip(),
                       'fields': [], 'methods': [], 'props': [], 'base': ''}
                rest = line.split(':', 1)[1] if ':' in line else ''
                mm = re.match(r'\s*(\S+)?', line[line.find(name)+len(name):])
                types[idx] = cur
                section = None
                continue
            if cur is None: continue
            s = line.strip()
            if s == '// Fields': section = 'fields'; continue
            if s == '// Properties': section = 'props'; continue
            if s == '// Methods': section = 'methods'; continue
            if s == '}' and not line.startswith('\t'): cur = None; continue
            if cur and section == 'fields':
                # field line ... ; // 0xNN
                mf = re.match(r'^(.*?)\s*;\s*// (0x[0-9A-Fa-f]+)', line)
                if mf:
                    decl = mf.group(1).strip()
                    # private readonly Type <Name>k__BackingField
                    mb = re.search(r'<([^>]+)>k__BackingField', decl)
                    if mb:
                        fname = mb.group(1)
                        ftype = decl.split(' ')[-2] if len(decl.split(' '))>1 else '?'
                        # type is everything before <Name>
                        ftype = decl[:decl.find('<')].split()[-1]
                        fname = '<' + fname + '>k__BackingField'
                    else:
                        toks = decl.split()
                        fname = toks[-1]
                        ftype = toks[-2] if len(toks)>=2 else '?'
                    cur['fields'].append((int(mf.group(2),16), ftype, fname, decl))
            elif cur and section == 'methods':
                mm = re.match(r'^(?:public|private|internal|protected|static|sealed|override|virtual|async|unsafe|readonly|extern|new|\[.*?\]\s*)*\s*(.*?)\s+([\w.<>$]+)\((.*)\)(?:\s*\{.*)?$', line)
                if mm and ' RVA:' not in line and '//' not in line and line.strip():
                    restype, mname, params = mm.group(1).strip(), mm.group(2), mm.group(3).strip()
                    # skip control-ish lines
                    if restype in ('return','if','else') or not mname: continue
                    pnames = []
                    if params:
                        depth=0; curp=''
                        parts=[]
                        for ch in params:
                            if ch in '<([': depth+=1
                            elif ch in '>)]': depth=max(0,depth-1)
                            if ch==',' and depth==0: parts.append(curp); curp=''
                            else: curp+=ch
                        if curp.strip(): parts.append(curp)
                        for p in parts:
                            p=p.strip()
                            m2=re.match(r'^(?:in |out |ref |params )*(.*?)(?:\s*=\s*.*)?$', p)
                            toks=p.split()
                            if toks: pnames.append(toks[-1].split('=')[0])
                    cur['methods'].append((restype, mname, pnames, params))
            elif cur and section == 'props':
                mp = re.match(r'^.*?\s([\w.<>$]+)\s*\{', line)
                if mp: cur['props'].append(mp.group(1))
    return types
if __name__ == '__main__':
    old = parse(root + r'\vendor\robrun-external-reader\dump\dump.cs')
    new = parse(root + r'\dump_new\dump.cs')
    import pickle
    pickle.dump((old,new), open(root + r'\tools\types.pkl','wb'))
    print('old', len(old), 'new', len(new))
    # show slice around old 4334..4338 vs new 4335..4339
    for i in range(4334, 4339):
        o=old.get(i); n=new.get(i+1)
        print('OLD', i, o['name'] if o else None, 'fields', len(o['fields']) if o else 0, 'methods', len(o['methods']) if o else 0)
        print('NEW', i+1, n['name'] if n else None, 'fields', len(n['fields']) if n else 0, 'methods', len(n['methods']) if n else 0)
    for i in [3349, 3364, 3451, 3723, 3946]:
        o=old[i]; n=new.get(i+1)
        print('OLD', i, o['name'], len(o['fields']), 'methodsparams', [p for _,_,ps,_ in o['methods'] if ps][:2])
        print('NEW+1', i+1, n['name'] if n else None, len(n['fields']), 'methodsparams', [p for _,_,ps,_ in n['methods'] if ps][:2] if n else None)
