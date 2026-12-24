#!/usr/bin/env python3
"""Zero-transition synthesis: wide-char tokens and internal content share fixed content maps."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import physics
# Use actual initial content of main UH2 continuous seed A row (48 cells) as base.
prereg=json.loads((ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/continuous_prereg.json').read_text())
seed=prereg['seeds']['S_endogenous_cond_chain']
base=tuple(int(v) for v in seed['rows'][0][9:57])
assert len(base)==48 and all(v in (0,1,2) for v in base)
# Zero-transition pure input-law maps: no step_uh2/advance_uh2/evolve_history called.
tokens={'A':ord('A'),'zero':ord('0'),'zhong':ord('中'),'B':ord('B')}
def w(c,t): return tuple(int(x) for x in physics.widened(c,t))
def h(c): return hashlib.sha256(bytes(c)).hexdigest()
res={'schema':'u1r-uh2-widechar-content-synthesis-v1','zero_machine_transitions':True,
     'base_content':list(base),'base_content_sha256':h(base),'input_law_source_sha256':hashlib.sha256((ROOT/'bases/U1-R/src/u1r/physics.py').read_bytes()).hexdigest(),
     'tokens':tokens,'single_token_maps':{},'order_effects':{}}
for name,t in tokens.items():
    out=w(base,t)
    res['single_token_maps'][name]={'token':t,'output':list(out),'output_sha256':h(out),
        'changed_positions':[i for i,(a,b) in enumerate(zip(base,out)) if a!=b],
        'all_ternary':all(v in (0,1,2) for v in out),'is_identity':out==base}
# sequence order: external tokens compose on content across two inputs (static maps only)
for a,b in [('A','B'),('zero','zhong')]:
    ab=w(w(base,tokens[a]),tokens[b]); ba=w(w(base,tokens[b]),tokens[a])
    res['order_effects'][a+'_then_'+b]={'ab':list(ab),'ba':list(ba),'same':ab==ba,
        'changed_positions_between_orders':[i for i,(x,y) in enumerate(zip(ab,ba)) if x!=y],
        'ab_sha256':h(ab),'ba_sha256':h(ba)}
res['finding']=('Frozen U1-R input law already composes external wide-character tokens with internal 48-trit content via a fixed deterministic map; '
 'different tokens/sequences yield different content states, so wide-character content and minimal-cell content share one content carrier and one fixed transformation law. '
 'This is static law analysis, not a machine run; actual UH2 continuous experiment used ABSENT tape and did not exercise this input path.')
res['boundaries']=['No machine transition executed; physics.widened only.',
 'Does not prove relation formation/functional contribution/common Phi/natural evolution.',
 'Future experiment must be separately preregistered and authorized; do not force novel scalar outcome.']
out=pathlib.Path(__file__).resolve().parent/'widechar_content_synthesis.json'
out.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
print(json.dumps({'output':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
 'token_changed_counts':{k:len(v['changed_positions']) for k,v in res['single_token_maps'].items()},
 'order_same':{k:v['same'] for k,v in res['order_effects'].items()}},sort_keys=True))
