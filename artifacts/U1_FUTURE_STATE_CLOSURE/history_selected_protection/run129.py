"""Fixed history-selected integration: matched continuation and separate opening."""
import gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'active_content_reentry'))
import run125 as g
from engineering.candidates.u1_history_selected_protection import HistorySelectedProtectionPool
r=g.r;CUT=3351;END=26245;OUT=P/'run129';enc=r.enc;H=r.H

def restore(cp,make):
    mode=dict(cp['payload']['pool_state']['items'])['pair_only']
    def factory():
        q=make();q.pair_only=mode;return q
    return r.restore_exact(factory,cp)

def prepare():
    J=json.loads((P/'protocol129.json').read_text());assert (J['cut'],J['end'],J['max_steps'])==(CUT,END,49140)
    for path,h in J['source_sha256'].items():assert H(r.ROOT/path)==h,path
    f=g.f.f;_,old,factory=f.prepare();assert old==r.read_checkpoint(f.OUT/'start.json')
    _,_,fresh=r.prepare()
    def make():return fresh(HistorySelectedProtectionPool)
    p=r.restore_exact(factory,old);assert not p.pair_only and not any(p.active_key(n) for n in p.nodes.values())
    p.__class__=HistorySelectedProtectionPool;p.active_reentry_events=[];p.protection_selection_events=[]
    new=r.capture_checkpoint(p,run_id=old['payload']['run_id']);a,b=old['payload'],new['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
    assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state'))
    assert set(bb)-set(aa)=={'active_reentry_events','protection_selection_events'} and all(bb[k]==v for k,v in aa.items())
    q=make();assert q._next_tick==0 and not q.pair_only and not q.copy_checks and not q.content_bootstrap_events and len(q.nodes)==1
    q.profile_record() # warm inherited input-hash cache before capture
    opening=r.capture_checkpoint(q,run_id='129-opening')
    for cp,cut in ((new,CUT),(opening,-1)):
        q=restore(cp,make);m,_=r.capture_node_tables(q,run_id=cp['payload']['run_id'],tick=max(0,cut));ids,mat=r.memory_rows_to_matrix(m)
        assert r.capture_checkpoint(q,run_id=cp['payload']['run_id'])==cp and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
    return new,opening,make

def arm(name,cut,cp,make):
    p=restore(cp,make);d=OUT/name;d.mkdir();r.write_checkpoint(d/'start.json',cp)
    assert p._next_tick==cut+1
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE';offset=len(p.events);first=False
    with (d/'attempts.jsonl').open('x') as ledger,gzip.open(d/'states.jsonl.gz','wt') as z:
        for t in range(cut+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,r.ns(p)])+'\n')
            if not first and p.protection_selection_events:
                r.write_checkpoint(d/'selection.json',r.capture_checkpoint(p,run_id=f'129-{name}-selection'));first=True
            if any(e[0]=='BIRTH' for e in p.events[offset:]):r.write_checkpoint(d/f'birth{t}.json',r.capture_checkpoint(p,run_id=f'129-{name}-birth{t}'))
            offset=len(p.events)
        ledger.write(enc(['end',done,done,status])+'\n')
    end=r.capture_checkpoint(p,run_id=f'129-{name}-end');r.write_checkpoint(d/'end.json',end);assert r.capture_checkpoint(restore(end,make),run_id=f'129-{name}-end')==end
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(arm=name,done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],selection=ev['protection_selection_events'],bootstrap=len(ev['content_bootstrap_events']),reentry=len(ev['active_reentry_events']))
    (d/'summary.json').write_text(enc(res)+'\n');(d/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(d.iterdir()) if x.is_file()));print(enc(res),flush=True);return res

def main():
    cp,opening,make=prepare()
    if '--preflight' in sys.argv:print('PASS zero-step preflight');return
    OUT.mkdir(exist_ok=False)
    results=[arm('matched',CUT,cp,make),arm('opening',-1,opening,make)]
    assert sum(x['done'] for x in results)<=49140
    (OUT/'summary.json').write_text(enc(results)+'\n')
if __name__=='__main__':main()
