"""Read-only joint transaction admission audit; pass extracted 138 and 141 roots."""
import gzip, json, pathlib, sys, hashlib

def analyze(root, task, arm):
    root=pathlib.Path(root)
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest, name=line.split(maxsplit=1)
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest, name
    p=root/'artifacts/U1_FUTURE_STATE_CLOSURE'/task/arm
    with gzip.open(p/'states.jsonl.gz','rt') as f:
        states={t:{n[0]:n for n in ns} for t,ns in map(json.loads,f)}
    with gzip.open(p/'events.json.gz','rt') as f: log=json.load(f)
    assert list(states)==list(range(22566,26246))
    transitions=[]; previous=None
    for t, nodes in states.items():
        n=nodes.get(8)
        if not n or not n[5]: continue
        slots=tuple(i for i in range(11) if 3*n[3][48+4*i]+n[3][49+4*i]==4)
        if slots!=previous:
            transitions.append([t,list(slots)]); previous=slots
    trace=[e for e in log['trace'] if e['uid']==8]
    alloc=[e for e in log['events'] if e[:1]==['ALLOC'] and e[2:4]==[8,9]]
    birth=[e for e in log['events'] if e[:1]==['BIRTH'] and e[2:4]==[8,9]]
    full=next(t for t,ns in states.items() if 9 in ns and all(v is not None for v in ns[9][3]))
    end=birth[0][1] if birth else max(states)
    gates=[e for e in log['generic_writes'] if e['uid']==8 and e['tick'] in {x[0] for x in transitions} and e['changed']]
    seals=[e for e in trace if e['op']==4 and e['child']==9 and e['tick']<=end]
    return states,dict(allocation=alloc[0][1],first_full=full,birth=birth[0][1] if birth else None,seal_slots=transitions,seal_before_alloc=sum(e['op']==4 and e['tick']<alloc[0][1] for e in trace),transaction_seals=seals,gate_receipts=gates,verified_write_count=sum(e['writer']==8 and e['recipient']==9 and e['actual_read'] and e['tick']<=end for e in log['copy_checks']))

def main():
    a,x=analyze(sys.argv[1],'allocation_arc_continuity','run138/arc')
    b,y=analyze(sys.argv[2],'source_cursor_preimage','run141/preimage')
    first=next(t for t in a if a[t]!=b[t]); assert first==25421
    assert x['seal_slots']==[[24230,[0,6]],[24348,[0]],[25012,[]],[25791,[10]]]
    assert y['seal_slots']==x['seal_slots'][:-1]
    assert x['allocation']==y['allocation']==24992
    assert x['first_full']==25772 and y['first_full']==25822
    assert x['birth']==25793 and y['birth'] is None
    assert len(x['transaction_seals'])==1 and not y['transaction_seals']
    assert x['gate_receipts'][-1]['address']==89 and x['gate_receipts'][-1]['new']==1
    print(json.dumps(dict(first_node_difference=first,arc=x,preimage=y,new_machine_steps=0),ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
