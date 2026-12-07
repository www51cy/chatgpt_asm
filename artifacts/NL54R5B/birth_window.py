from run import *
s=json.loads((R/'dependency/results/P11_checkpoint.json').read_text()); assert state_sha(s)=='d70266e8d5f35390099caa0458d8bfbdd2084f8161b9b6984665893dab35057d'
p=restore_state(copy.deepcopy(s),T52); start=p._next_tick
for t in range(start,608681):
    p.step(t)
    assert p.checked==len(p.copy_checks) and not p.pair_only
    p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
assert any(e[:4]==('BIRTH',608680,39,41) for e in p.events)
s=snapshot_state(p); (R/'UID41_checkpoint.json').write_text(json.dumps(s,sort_keys=True,separators=(',',':')))
q=restore_state(copy.deepcopy(s),T52); z=copy.deepcopy(p); consumed=len(z.copy_checks); z.copy_checks=[];z.checked=0
assert state_sha(snapshot_state(p))==state_sha(snapshot_state(q))==state_sha(snapshot_state(z))
# Preserve the uninterrupted object's history. New event/copy records compared by suffix.
old_e=len(p.events); old_c=len(p.copy_checks); old_p=len(p.provenance); old_g=len(p.generic_writes)
reads=[]; rows=[];phase=[]; obs=copy.deepcopy(q)
for k in ('_update_states','instruction_order','_instr_loop'):
    orig=getattr(obs,k)
    def wrap(self,*args,_k=k,_orig=orig,**kw):
        a=state_sha(snapshot_state(self)); ret=_orig(*args,**kw);phase.append([args[0],_k,a,state_sha(snapshot_state(self))]);return ret
    setattr(obs,k,types.MethodType(wrap,obs))
for t in range(608681,608895):
    pre=len(p.trace)
    for a in (p,q,z,obs):
        a.step(t);assert a.checked==len(a.copy_checks)
    compare(q,obs)
    assert snapshot_state(p)==snapshot_state(q)==snapshot_state(z)
    assert p.events[old_e:]==q.events==z.events[old_e:]
    assert p.copy_checks[old_c:]==q.copy_checks==z.copy_checks
    assert p.provenance[old_p:]==q.provenance==z.provenance[old_p:]
    assert p.generic_writes[old_g:]==q.generic_writes==z.generic_writes[old_g:]
    for v in p.trace[pre:]:
        addr=v['arg'] if v['op']==6 and v['arg']<=7 else v['ptr']
        if v['uid']==41 and v['op'] in (1,6) and addr in (28,35):reads.append([t,addr,v['pc'],v['op'],p.nodes[41].reg,p.nodes[41].mem[addr]])
    rows.append([t,state_sha(snapshot_state(p)),len(p.copy_checks),len(q.copy_checks),len(z.copy_checks)])
assert [(x[0],x[1]) for x in reads]==[(608852,28),(608854,28),(608894,35)],reads
with (R/'UID41_ticks.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['tick','projection_sha','native_checks','restore_checks','trim_checks']);w.writerows(rows)
with (R/'UID41_phases.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['tick','method','before_sha','after_sha']);w.writerows(phase)
res=dict(prefix_ticks=608681-start,suffix_ticks=len(rows),suffix_arms=4,actual_ticks=608681-start+4*len(rows),consumed_checks_at_birth=consumed,new_checks=len(q.copy_checks),new_events=q.events,reads=reads,birth_values=[s['nodes'][[v[0] for v in s['nodes']].index(41)][3][j] for j in (28,35)],attributes=len(vars(q)),phase_calls=len(phase),scope='fixed natural input and restored P11 prefix; comparison through first observed reads; not a proof of all future state sufficiency or functional effect')
(R/'UID41_result.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
