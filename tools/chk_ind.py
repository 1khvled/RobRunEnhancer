root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for p in (root + r'\vendor\robrun-external-reader\dump\dump.cs', root + r'\dump_new\dump.cs'):
    lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
    for i,l in enumerate(lines):
        if l.startswith('public class fzy ') or l.startswith('public class BattleEntitiesModel '):
            for k in range(i, i+8):
                print(repr(lines[k][:80]))
            break
