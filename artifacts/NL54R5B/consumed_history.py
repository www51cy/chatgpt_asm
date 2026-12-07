from run import *
s=json.loads((R/'dependency/results/P11_checkpoint.json').read_text());assert state_sha(s)=='d70266e8d5f35390099caa0458d8bfbdd2084f8161b9b6984665893dab35057d'
p=restore_state(copy.deepcopy(s),T52);start=p._next_tick
for t in range(start,608681):
    p.step(t);assert p.checked==len(p.copy_checks) and not p.pair_only
    p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
assert snapshot_state(p)==json.loads((R/'UID41_checkpoint.json').read_text())
q=copy.deepcopy(p);old=len(p.copy_checks);q.copy_checks=[];q.checked=0;old_e=len(p.events);prior_validated=set(p.validated)
assert old>0 and not p.pair_only and p.checked==old
rows=[];births=[];full_checks=0
for t in range(608681,620113):
    e=len(p.events);p.step(t);q.step(t)
    assert p.checked==len(p.copy_checks) and q.checked==len(q.copy_checks)
    assert snapshot_state(p)==snapshot_state(q)
    assert p.copy_checks[old:]==q.copy_checks
    assert p.events[e:]==q.events[e:]
    for event in p.events[e:]:
        if event[0]=='BIRTH':
            b=event[3];assert p.nodes[b].mem==q.nodes[b].mem;births.append([*event[:5],list(p.nodes[b].mem)])
    if t%1000==0 or t in (608681,620112) or len(p.events)>e:
        a,b=vars(p),vars(q);assert set(a)==set(b)
        for k in a:
            if k in ('copy_checks','checked'):continue
            if k=='nodes':assert nodes(p)==nodes(q),k
            elif k=='rng':assert a[k].getstate()==b[k].getstate(),k
            else:assert a[k]==b[k],k
        full_checks+=1
    rows.append([t,state_sha(snapshot_state(p)),len(p.copy_checks),len(q.copy_checks),len(p.validated),len(p.leases)])
    for a in (p,q):
        a.trace.clear();a.copy_writes.clear();a.uid_before.clear();a.uid_after.clear()
assert [(b[1],b[2],b[3]) for b in births]==[(620112,41,42)]
assert len(q.copy_checks)>0
with (R/'consumed_history_ticks.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['tick','projection_sha','native_checks','trim_checks','validated_count','lease_count']);w.writerows(rows)
res=dict(prefix_ticks=608681-start,suffix_ticks=len(rows),actual_ticks=608681-start+2*len(rows),removed_consumed_checks=old,new_checks=len(q.copy_checks),new_validated=sorted(p.validated-prior_validated),births=births,full_attribute_comparison_cuts=full_checks,scope='fixed original profile pair_only=False, completed-tick cut, no change to native physics; original history output intentionally differs; not a global proof for all profiles or snapshots')
(R/'consumed_history_result.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
