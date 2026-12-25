import re,json,sys
p=r'C:\Users\Abdelli\Projects\RobRunEnhancer\dump_new\script.json'
s=open(p,encoding='utf-8').read()
# find methods with fzy$$
for m in re.finditer(r'"Address": (\d+),\s*"Name": "([^"]*fzy\$\$[^"]*)",\s*"Signature": "([^"]*)"', s):
    print(m.group(1), m.group(2), m.group(3))
