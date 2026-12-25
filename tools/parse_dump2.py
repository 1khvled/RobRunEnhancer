import re, pickle, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
TYPE_RE = re.compile(r'^(?:public|private|internal|protected)?\s*(?:sealed\s+|abstract\s+|static\s+|unsafe\s+)*(class|struct|enum|interface)\s+([^\s:{]+)')
def clean_type(t):
    t = t.replace('&','').strip()
    t = re.sub(r'\s+', ' ', t)
    return t
def split_top(s):
    parts=[]; depth=0; cur=''
    for ch in s:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth=max(0,depth-1)
        if ch==',' and depth==0:
            parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    return parts
def parse(path):
    types = {}
    cur=None; section=None; ns=''
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('// Namespace: '):
                ns = line[len('// Namespace: '):].strip(); continue
            indented = line[:1] == '\t'
            if not indented and not line.startswith('//') and line.strip() and line.strip() != '{':
                m = TYPE_RE.match(line)
                if m and '// TypeDefIndex:' in line:
                    kind, name = m.group(1), m.group(2)
                    idx = int(line.rsplit('// TypeDefIndex:',1)[1].strip())
                    hdr = line.strip()
                    rest = hdr.split('// TypeDefIndex')[0]
                    nmpos = rest.find(name)
                    after = rest[nmpos+len(name):].strip()
                    base=''; ifaces=[]
                    if after.startswith(':'):
                        hl = split_top(after[1:].strip())
                        if hl:
                            base = hl[0]
                            ifaces = hl[1:]
                    cur = {'idx':idx,'name':name,'kind':kind,'ns':ns,'header':hdr,'fields':[],'methods':[],'props':[],'base':base,'ifaces':ifaces}
                    types[idx]=cur; section=None
                    continue
                if cur is not None:
                    cur=None; section=None; continue
            if cur is None: continue
            s=line.strip()
            if s=='// Fields': section='fields'; continue
            if s=='// Properties': section='props'; continue
            if s=='// Methods': section='methods'; continue
            if s.startswith('//') or not s: continue
            if section=='fields':
                mf = re.match(r'^(.*?)\s*;\s*//\s*(0x[0-9A-Fa-f]+)\s*$', s)
                if mf:
                    decl = mf.group(1).strip(); off=int(mf.group(2),16)
                    is_static = bool(re.search(r'\bstatic\b', decl))
                    mname = re.search(r'([A-Za-z0-9_<>$.|]+)$', decl)
                    fname = mname.group(1) if mname else '?'
                    ftype = decl[:mname.start()].strip() if mname else ''
                    ftype = re.sub(r'^(?:(?:private|public|protected|internal|readonly|volatile|static|new|const)\s+)+', '', ftype).strip()
                    cur['fields'].append({'off':off,'type':clean_type(ftype),'name':fname,'static':is_static,'decl':decl})
            elif section=='methods':
                if ' RVA:' in s: continue
                mm = re.match(r'^(.*?)\s+([A-Za-z0-9_.<>$|]+)\s*\((.*)\)\s*(?:\{.*|\{\}|;)?\s*$', s)
                if mm:
                    pre = mm.group(1).strip(); mn=mm.group(2); params=mm.group(3).strip()
                    is_static = 'static' in pre.split()
                    rtxt = re.sub(r'^(?:(?:public|private|protected|internal|readonly|static|new|virtual|override|abstract|sealed|extern|unsafe|async|partial|final)\s+)+','',pre).strip()
                    ptypes=[]
                    if params:
                        for p in split_top(params):
                            p = re.sub(r'=.*$','',p).strip()
                            toks = p.split()
                            if len(toks)>=2: ptypes.append(clean_type(' '.join(toks[:-1])))
                            else: ptypes.append(clean_type(p))
                    cur['methods'].append({'ret':clean_type(rtxt),'name':mn,'params':ptypes,'static':is_static})
            elif section=='props':
                mp = re.match(r'^(.*?)\s+([A-Za-z0-9_.<>$|]+)\s*\{', s)
                if mp:
                    pre = mp.group(1).strip(); pn=mp.group(2)
                    ptxt = re.sub(r'^(?:(?:public|private|protected|internal|static|virtual|override|abstract|new)\s+)+','',pre).strip()
                    cur['props'].append({'name':pn,'type':clean_type(ptxt)})
    return types
old = parse(root + r'\vendor\robrun-external-reader\dump\dump.cs')
new = parse(root + r'\dump_new\dump.cs')
pickle.dump((old,new), open(root + r'\tools\types2.pkl','wb'))
print('parsed old', len(old), 'new', len(new))
for i in (5546, 7965, 5556, 7828, 5536):
    t=old[i]; print('OLD', i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), 'props', [p['name'] for p in t['props']][:4], 'methods', [(m['ret'][:18], m['name']) for m in t['methods'][:3]])
for i in (6552, 6568, 9782, 9578, 6539):
    t=new[i]; print('NEW', i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), 'base', t['base'], 'ifaces', t['ifaces'][:2], 'props', [p['name'] for p in t['props']][:4], 'methods', [(m['ret'][:18], m['name']) for m in t['methods'][:3]])
