"""Finite pure-law response study on actual sealed §112 tick-end write rows."""
import collections,csv,gzip,hashlib,itertools,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; D=P.parent/'inherited_execution/run112'
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from asm_core.state import candidate_step,reference_step,flat,unpack
from engineering.candidates.u1_rule_superposition import response
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text());spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert H(ROOT/spec['path'])==spec['sha256']
mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
for l in mf.read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h,f
for l in (D/'SHA256SUMS').read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(D/f)==h,f
rows=dict(map(json.loads,gzip.open(D/'states.jsonl.gz','rt'))); E=json.load(gzip.open(D/'events.json.gz'));end=max(rows)
counts=collections.Counter(); data=[]; witnesses=[]
for e in E['copy_checks']:
 t,u,c,a=e['tick'],e['writer'],e['recipient'],e['ptr'];ns={n[0]:n for n in rows[t]}
 if not(e['actual_read'] and u!=c and u in ns and c in ns and ns[c][5] and ns[u][9]==c and ns[c][1]==u):continue
 counts['screen']+=1;i=(a-48)%3;r=45+i;old,new=ns[c][3][r],ns[u][3][r]
 if old==new:continue
 counts['different']+=1
 if t==end:counts['no_next_input']+=1;continue
 z=unpack(ns[c][3][:48]);ch=tape[t+1];base=flat(candidate_step(z,ch));assert base==flat(reference_step(z,ch))
 joint,o,n,terms=response(z,ch,i,new);only_old,*_=response(z,ch,i,new,True,False);only_new,*_=response(z,ch,i,new,False,True);none,*_=response(z,ch,i,new,False,False)
 assert base==only_old; assert [k for k in range(48) if joint[k]!=base[k]] in ([],[14*i+6,42+i]);assert joint[45:]==base[45:]
 counts['native_projection_pass']+=1
 p=14*i+6;possible=set()
 for r0 in range(3):
  x=list(flat(z));x[r]=r0;possible.add(flat(candidate_step(unpack(x),ch))[p])
 distinct=o is not None and n is not None and o!=n
 independent=distinct and joint!=only_old and joint!=only_new
 impossible=joint[p] not in possible
 if distinct:counts['distinct_active_routes']+=1
 if independent:counts['both_nonzero_ablation']+=1
 if impossible:counts['not_single_rule_representable']+=1;assert independent
 next_c=next((x for x in rows[t+1] if x[0]==c),None);matches=bool(next_c and tuple(next_c[3][:48])==base)
 if matches:counts['native_next_tick_exact']+=1
 row=dict(tick=t,writer=u,recipient=c,program=a,section=i,old_rule=old,new_rule=new,selector=z.base.T[i],old_route=o,new_route=n,old_term=terms[o] if o is not None else 0,new_term=terms[n] if n is not None else 0,none=none[p],old=only_old[p],new=only_new[p],joint=joint[p],possible=''.join(map(str,sorted(possible))),independent=independent,unrepresentable=impossible,native_next_tick_exact=matches)
 data.append(row)
 if impossible:witnesses.append(row)
assert counts['screen']==268 and counts['different']==170
# Four functions on F3^2 are distinct; at most three fixed rule symbols.
forms=[tuple((a*x+b*y)%3 for x,y in itertools.product(range(3),repeat=2)) for a,b in itertools.product(range(2),repeat=2)];assert len(set(forms))==4
with (P/'responses116.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
print(json.dumps(dict(counts=dict(counts),first_unrepresentable=witnesses[0] if witnesses else None,first_independent=next((x for x in data if x['independent']),None),route_forms=4,rule_symbols=3,whole_machine_steps=0,rows=len(data)),sort_keys=True,separators=(',',':')))
