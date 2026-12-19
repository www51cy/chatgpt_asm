"""One fixed §118 output-factorial at the actual §117 second composition.
No candidate law change: one-shot interventions after actual _update_states,
before gate/ISA. The original compose receipt remains, plus intervention receipt.
"""
import sys, json, gzip, hashlib, csv, collections
from pathlib import Path
P=Path(__file__).resolve().parent; D=P.parent/'joint_contribution'; sys.path.insert(0,str(D))
import run117 as r
CUT=3351; END=6093; T=CUT+1; OUT=P/'run118'; RAW=D/'run117'
H=r.H; enc=r.enc

def preflight():
    p,_,fresh=r.prepare()
    for line in (RAW/'SHA256SUMS').read_text().splitlines():
        h,f=line.split(maxsplit=1);assert H(RAW/f)==h,f
    cp=r.read_checkpoint(RAW/'fact/cut3351.json');assert H(RAW/'fact/cut3351.json')=='695b2b9473230d9e749048ae1e3208b7f644ece7131e34b84290861adafa3200'
    q=r.restore_exact(fresh,cp);assert q._next_tick==T and q.joint_token=={(1,2):(CUT,0,1)}
    z=r.unpack(q.nodes[2].mem[:48]);ch=q.input_tape[T]; outputs={}
    for a,b in [(0,0),(0,1),(1,0),(1,1)]:
        out,o,n,terms=r.response(z,ch,0,1,bool(a),bool(b));outputs[f'{a}{b}']=list(out)
    assert o!=n and terms[o]==terms[n]==1 and outputs['01']==outputs['10'];assert [outputs[k][6] for k in ('00','01','10','11')]==[1,2,2,0]
    return fresh,cp,outputs

def one(p,arm,outputs,d):
    old=r.JointRuleResponsePool._update_states; record=[]
    def wrapped(self,t):
        assert self is p and t==T
        off=len(self.joint_events);old(self,t)
        if arm=='10':
            assert len(self.joint_events)==off and tuple(self.nodes[2].mem[:48])==tuple(outputs['10'])
        else:
            ev=self.joint_events[off:];assert len(ev)==1 and ev[0]['kind']=='compose' and ev[0]['pair']==(1,2)
            before=list(self.nodes[2].mem[:48]);assert before==outputs['11']
            after=outputs[arm];assert {i for i in range(48) if before[i]!=after[i]}<= {6,42}
            self.nodes[2].mem[:48]=after
            record.append(dict(tick=t,phase='post_update_pre_gate',uid=2,arm=arm,original=before,replaced=after))
    r.JointRuleResponsePool._update_states=wrapped
    try:p.step(T)
    finally:r.JointRuleResponsePool._update_states=old
    (d/'receipt.json').write_text(enc(record)+'\n')

def arm_run(fresh,cp,outputs,arm,stop):
    d=OUT/arm;d.mkdir();q=r.restore_exact(fresh,cp);rid='118-common';r.write_checkpoint(d/'start.json',r.capture_checkpoint(q,run_id=rid))
    if arm=='10':
        del q.joint_token[(1,2)];r.write_checkpoint(d/'withdrawn.json',r.capture_checkpoint(q,run_id=rid))
    off={k:len(v) for k,v in r.logs(q).items()};done=0;status='BUDGET_COMPLETE'
    with (d/'attempts.jsonl').open('x') as ledger,gzip.open(d/'states.jsonl.gz','wt') as f:
        for t in range(T,stop+1):
            if not any(n.live for n in q.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush()
            if t==T:one(q,arm,outputs,d)
            else:q.step(t)
            done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();f.write(enc([t,r.ns(q)])+'\n')
            if t==T:r.write_checkpoint(d/'first.json',r.capture_checkpoint(q,run_id=rid))
        ledger.write(enc(['end',done,done,status])+'\n')
    end=r.capture_checkpoint(q,run_id=rid);r.write_checkpoint(d/'end.json',end);assert r.capture_checkpoint(r.restore_exact(fresh,end),run_id=rid)==end
    m,_=r.capture_node_tables(q,run_id=rid,tick=CUT+done);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==end
    ev={k:v[off[k]:] for k,v in r.logs(q).items()}
    with gzip.open(d/'events.json.gz','wt') as f:f.write(enc(ev))
    return done

def inspect():
    fresh,cp,outputs=preflight();facts=dict(map(json.loads,gzip.open(RAW/'fact/states.jsonl.gz','rt')));old=dict(map(json.loads,gzip.open(RAW/'remove_second/states.jsonl.gz','rt')))
    rows={a:dict(map(json.loads,gzip.open(OUT/a/'states.jsonl.gz','rt'))) for a in ('00','01','10','11')};assert rows['11'][T]==facts[T] and rows['10'][T]==old[T]==rows['01'][T]
    # Compare full same-run-id checkpoints after real tick, not only node arrays.
    a,b=[r.read_checkpoint(OUT/k/'first.json')['payload'] for k in ('01','10')];assert all(a[k]==b[k] for k in a if k!='pool_state');aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert set(aa)==set(bb);diff=sorted(k for k in aa if aa[k]!=bb[k]);assert diff==['joint_events'],diff
    # Source scan: this ledger is appended only, never consumed by candidate physics.
    import ast
    refs=[]
    for f in list((r.ROOT/'engineering/candidates').glob('*.py'))+list((r.ROOT/'bases/U1/G14J/source/asm_core').rglob('*.py')):
        tree=ast.parse(f.read_text())
        for n in ast.walk(tree):
            if isinstance(n,ast.Attribute) and n.attr=='joint_events':refs.append([str(f.relative_to(r.ROOT)),n.lineno,type(n.ctx).__name__])
    assert all(x[0].endswith('u1_joint_rule_response.py') for x in refs)
    facte=json.load(gzip.open(RAW/'fact/events.json.gz'));olde=json.load(gzip.open(RAW/'remove_second/events.json.gz'));nonee=json.load(gzip.open(OUT/'00/events.json.gz'));none=rows['00'];node=lambda s,t,u:next((n for n in s[t] if n[0]==u),None)
    # Complete factual successor program writer/source ledger. All pending program writes have exact check receipts.
    prov=[x for x in facte['provenance'] if x['writer']==2 and x['recipient']==3];checks={(x['tick'],x['ptr'],x['pc']):x for x in facte['copy_checks'] if x['writer']==2 and x['recipient']==3};assert len(prov)==len(checks)
    tr={(x['tick'],x['uid']):x for x in facte['trace']};last={};by_addr=collections.defaultdict(list);outrows=[]
    for x in prov:
        c=checks[x['tick'],x['ptr'],x['instruction_pc']];s=c['source'];assert s and s['value']==x['new'];src=tr[s['tick'],2];assert src['op']==s['op'];actual_addr=src['ptr'] if src['op']==1 or src['arg']>7 else src['arg'];assert src['op'] in (1,6)
        rr=dict(tick=x['tick'],address=x['ptr'],new=x['new'],changed=x['changed'],source_tick=s['tick'],source_op=s['op'],source_addr=actual_addr,actual_read=c['actual_read']);outrows.append(rr);by_addr[x['ptr']].append(rr);last[x['ptr']]=rr
    assert set(last)==set(range(48,92));birth=node(facts,6093,3);parent=node(facts,6093,2);assert all(last[i]['new']==birth[3][i] for i in last)
    with (P/'successor118.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(outrows[0]));w.writeheader();w.writerows(outrows)
    def metrics(arm,s,e):
        b=[x[:5] for x in e['events'] if x[0]=='BIRTH' and x[1]>=T];loss=next((t for t in s if t>=T and (node(s,t,2) is None or node(s,t,2)[3][72:74]!=[1,1])),None);return dict(arm=arm,births=b,opcode_loss=loss,allocations=[x for x in e['events'] if x[0]=='ALLOC' and x[1]>=T],checks=sum(x['actual_read'] and x['writer']==2 and x['recipient']==3 and x['tick']>=T for x in e['copy_checks']),terminal=[[n[0],sum(v is not None for v in n[3])] for n in s[max(s)]])
    # Check every new attempted/completed tick and complete endpoint recovery.
    for arm,s in rows.items():
        d=OUT/arm;assert list(s)==list(range(T,max(s)+1));q=r.restore_exact(fresh,r.read_checkpoint(d/'end.json'));assert r.ns(q)==s[max(s)]
        with (d/'attempts.jsonl').open() as f:
            for i,t in enumerate(s,1):assert json.loads(next(f))==['attempt',t,i] and json.loads(next(f))==['done',t,i]
            end=json.loads(next(f));assert end[:3]==['end',len(s),len(s)] and not f.read()
    res=dict(steps=sum(map(len,rows.values())),pure_outputs={k:[v[6],v[42]] for k,v in outputs.items()},one_step_full_checkpoint_diff=diff,source_attribute_refs=refs,arms=[metrics('11',facts,facte),metrics('10',old,olde),metrics('00',none,nonee)],successor=dict(program_writes=len(prov),source_counts=dict(collections.Counter(str(x['source_op']) for x in outrows)),last_source_counts=dict(collections.Counter(str(x['source_op']) for x in last.values())),parent_child_program_differences=sum(parent[3][i]!=birth[3][i] for i in last),opcode_last_writes=[last[i] for i in range(72,76)]),new_only_future_run='not executed: same complete checkpoint except append-only joint_events, fixed candidate/input conditional equivalence')
    print(enc(res));return res

def main():
    fresh,cp,outputs=preflight()
    if '--preflight' in sys.argv:print(enc(dict(status='PASS',outputs={k:[v[6],v[42]] for k,v in outputs.items()},steps=0)));return
    if '--verify' in sys.argv:inspect();return
    OUT.mkdir(exist_ok=False)
    for arm,stop in [('11',T),('10',T),('01',T),('00',END)]:arm_run(fresh,cp,outputs,arm,stop)
    res=inspect();(P/'evidence118.json').write_text(enc(res)+'\n')
if __name__=='__main__':main()
