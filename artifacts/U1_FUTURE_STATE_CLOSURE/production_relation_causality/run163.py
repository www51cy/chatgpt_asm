"""§163 prepared matched intervention; --preflight is the only approved mode.
No dynamic run has been authorized by this preparation. The future run() is
for explicit A authorization after independent D review, not automatic execution.
"""
import argparse, csv, gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from state_matrix import capture_node_tables, memory_rows_to_matrix
from asm_core._bootstrap.node import Node
from asm_core._bootstrap.isa import decode_instruction
from engineering.candidates.u1_witnessed_writer_handoff import WitnessedWriterHandoffPool, handoff_destination
from engineering.candidates.u1_effective_source_inheritance import EffectiveSourceInheritancePool, effective_source_address

P=Path(__file__).resolve().parent; ROOT=P.parents[2]
A=P.parent/'integrated_opening'; B=P.parent/'production_relation_factorization'; OUT=P/'run163'
sys.path.insert(0,str(A)); sys.path.insert(0,str(B))
from run161 import ns, enc, H, load, gz
from verify162 import replay
END=26245

def canon(x): return json.loads(enc(x))
def write_json(path,x): path.write_text(enc(x)+'\n',encoding='utf-8')
def pairkey(pair): return tuple(pair)
def select_node(rows,uid): return next(n for n in rows if n[0]==uid)
def assert_restore(cp,fresh):
    p=fresh(); p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only']
    restore_checkpoint(p,cp); assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
    rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='initial' if p._next_tick==0 else 'post_tick')
    assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n[3] for n in ns(p)]
    assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
    return p

class WriterConsumptionOffPool(WitnessedWriterHandoffPool):
    """Explicit CF only: retain witness, suppress its routing at one observed pair.
    All other scope calls and _after_slot (including real delivery advances,
    relation building and completion witness) remain inherited. A witness is not
    deleted, so automatic contract reformation cannot defeat this intervention.
    """
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw)
        self.scope_ablation={}; self.scope_ablation_events=[]
    def profile_record(self):
        r=super().profile_record(); r['counterfactual']='writer address selection off for serialized pair only'; return r
    def _scope(self,node,source):
        target=tuple(self.scope_ablation.get('pair',()))
        if node is None or (node.uid,node.child)!=target or target not in self.writer_handoffs:
            return super()._scope(node,source)
        pair=EffectiveSourceInheritancePool._scope(self,node,source)
        if pair is None: return None
        assert pair==target
        contract=self.writer_handoffs[pair]; address=self.delivery_cursor.get(pair,node.ptr)
        joint=handoff_destination(self.nodes[pair[1]].mem,address,self.delivery_stride[node.uid],node.reg,contract['base'],contract['word'])
        self.scope_ablation_events.append(dict(tick=self._next_tick,pair=pair,trace_offset=len(self.trace),pc=node.pc,source=source.copy(),stride_address=address,joint_address=joint))
        # No write to the cursor here: inherited _instr_loop uses the stride cursor.
        return pair

def preflight():
    spec=json.loads((P/'protocol163.json').read_text()); assert spec['end']==END
    for line in (P/'INPUT_SHA256SUMS').read_text().splitlines():
        h,n=line.split(maxsplit=1); assert H((ROOT/n).read_bytes())==h,n
    original=A/'run161'; arm=original/'opening'
    for line in (original/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(); f=original/n if n in ('preflight.json','status.json') else arm/n if n.endswith('.gz') else arm/(n+'.gz')
        b=f.read_bytes(); assert H(gzip.decompress(b) if f.name.endswith('.gz') and not n.endswith('.gz') else b)==h,n
    start=load(arm/'start.json.gz'); terminal=load(arm/'end.json.gz')
    d=dict(verify_checkpoint(start)['pool_state']['items']); tape=d['_input_tape']; seed=spec['seed']
    assert start['sha256']==spec['opening_checkpoint'] and H(tape.encode())==spec['tape_sha256'] and len(tape)==68488
    assert seed==''.join(map(str,d['initial_state']['items']))
    def fresh(cls=WitnessedWriterHandoffPool): return cls(seed,capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    opening=assert_restore(start,fresh); assert opening._next_tick==0 and len(opening.nodes)==1 and not opening.writer_handoffs and not opening.delivery_stride
    terminal_pool=assert_restore(terminal,fresh)
    e=load(arm/'events.json.gz')
    with gzip.open(arm/'states.jsonl.gz','rt') as f: states=dict(map(json.loads,f))
    assert list(states)==list(range(END+1)) and ns(terminal_pool)==states[END]
    with gzip.open(arm/'attempts.jsonl.gz','rt') as f:
        for t in states: assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    # Consume §162 actual relation rows, conditional replay code, and birth matrix.
    data=json.loads((B/'evidence162.json').read_text()); old,new=data['old_grant'],data['new_grant']; witness=data['witness']; pair=tuple(witness['pair'])
    assert old['uid']==pair[0] and new['uid']==pair[1] and old['tick']==spec['stride_cut'] and witness['tick']==spec['writer_cut']
    assert old in e['delivery_events'] and new in e['delivery_events'] and witness in e['writer_handoff_events']
    advances=[x for x in e['delivery_events'] if x['kind']=='advance' and tuple(x['pair'])==pair]
    with (B/'relation162.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==len(advances)==92
    for r,x in zip(rows,advances,strict=True): assert (int(r['tick']),int(r['value']),int(r['joint_address']))==(x['tick'],x['source']['value'],x['address'])
    values=[int(r['value']) for r in rows]; native=[int(r['native_ptr']) for r in rows]; stride=old['stride']; first=advances[0]['address']; word=witness['word']; base=witness['base']
    joint,jrows=replay(values,native,stride,first,base,word,'joint'); bare,brows=replay(values,native,stride,first,base,word,'stride'); assert joint==select_node(states[new['tick']],pair[1])[3]
    with (B/'matrix162.csv').open() as f: matrices={r[0]:[None if x=='' else int(x) for x in r[1:]] for r in list(csv.reader(f))[1:]}
    assert matrices['joint']==matrices['actual_birth']==joint and matrices['stride']==bare
    div=next(i for i,(a,b) in enumerate(zip(jrows,brows,strict=True)) if a[0]!=b[0]); x=advances[div]; assert div==1 and x['tick']==spec['first_discriminating_write']
    # This is a synthetic slot fixture built from actual tick-end material + the
    # following native trace/receipt, NOT a full intermediate checkpoint.
    row=next(z for z in e['trace'] if z['tick']==x['tick'] and z['uid']==pair[0] and z['op']==2 and z['child']==pair[1])
    def fixture(cls):
        m=fresh(cls); m.nodes={n[0]:Node(*n) for n in states[witness['tick']]}
        m.delivery_stride[pair[0]]=stride; m.delivery_cursor[pair]=advances[0]['target']; m.writer_handoffs[pair]=dict(base=base,word=tuple(word))
        n=m.nodes[pair[0]]; n.pc=row['pc']; n.ptr=int(rows[div]['native_ptr']); n.reg=x['source']['value']
        if isinstance(m,WriterConsumptionOffPool): m.scope_ablation={'pair':list(pair)}
        return m,n
    f,n=fixture(WitnessedWriterHandoffPool); assert f._scope(n,x['source'])==pair and f.delivery_cursor[pair]==x['address']
    w,n=fixture(WriterConsumptionOffPool); before=w.writer_handoffs.copy(); assert w._scope(n,x['source'])==pair and w.delivery_cursor[pair]==brows[div][0] and w.writer_handoffs==before
    assert w.scope_ablation_events[-1]['joint_address']==x['address'] and w.scope_ablation_events[-1]['stride_address']==brows[div][0]
    # No inherited stride => no valid scoped delivery, even with identical slot.
    z,n=fixture(WitnessedWriterHandoffPool); del z.delivery_stride[pair[0]]; z.writer_handoffs.clear(); assert z._scope(n,x['source']) is None
    # Invalid source and non-target calls must not activate the intervention.
    w,n=fixture(WriterConsumptionOffPool); assert w._scope(n,dict(x['source'],value=(n.reg+1)%3)) is None and not w.scope_ablation_events
    w,n=fixture(WriterConsumptionOffPool); w.scope_ablation={'pair':[pair[0]+1,pair[1]]}; assert w._scope(n,x['source'])==pair and w.delivery_cursor[pair]==x['address'] and not w.scope_ablation_events
    assert capture_checkpoint(opening,run_id='161-opening')==start
    # Exact subclass serialization tested at the genuine opening with no steps.
    # This is a checkpoint schema test, not the later intervention preimage.
    q=assert_restore(start,fresh); q.__class__=WriterConsumptionOffPool; q.scope_ablation={'pair':list(pair)}; q.scope_ablation_events=[]
    cp=capture_checkpoint(q,run_id='161-opening'); checkpoint_delta(start,cp,('pool_class','pool_mro','profile_record'),(),('scope_ablation','scope_ablation_events'))
    assert_restore(cp,lambda:fresh(WriterConsumptionOffPool))
    assert spec['max_steps']==END+1+(END-spec['stride_cut'])+(END-spec['writer_cut'])
    return dict(spec=spec,fresh=fresh,start=start,terminal=terminal,events=e,states=states,pair=pair,witness=witness,stride=stride,report=dict(machine_steps=0,opening_checkpoint=start['sha256'],terminal_checkpoint=terminal['sha256'],raw_hashes=7,source_fixed_rows=92,matrices_match=True,factual_slot_address=x['address'],suppressed_slot_address=brows[div][0],first_discriminating_write=x['tick'],stride_cut=old['tick'],writer_cut=witness['tick'],contract_retained=True,invalid_source_no_hit=True,non_target_parity=True,intervention_checkpoint_schema_test=True,full_cut_reconstruction='NOT_EXECUTED',dynamic_arms='NOT_EXECUTED'))

def checkpoint_delta(a,b,allowed_top,changed_fields,new_fields=()):
    pa,pb=a['payload'],b['payload']; aa,bb=dict(pa['pool_state']['items']),dict(pb['pool_state']['items'])
    assert all(pa[k]==pb[k] for k in pa if k not in allowed_top+('pool_state',))
    assert set(bb)-set(aa)==set(new_fields) and not set(aa)-set(bb)
    assert {k for k in aa if aa[k]!=bb[k]}==set(changed_fields)

def factual(ctx):
    spec=ctx['spec']; fresh=ctx['fresh']; p=assert_restore(ctx['start'],fresh)
    off={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}; cuts={}; d=OUT/'fact'; d.mkdir()
    gz(d/'start.json.gz',enc(ctx['start']).encode())
    with (d/'attempts.jsonl').open('x',buffering=1) as a,gzip.open(d/'states.jsonl.gz','wt') as z:
        for t in range(END+1):
            a.write(enc(['attempt',t])+'\n'); p.step(t); a.write(enc(['done',t])+'\n'); row=ns(p); z.write(enc([t,row])+'\n')
            assert row==ctx['states'][t],t
            if t in (spec['stride_cut'],spec['writer_cut']):
                cp=capture_checkpoint(p,run_id=f'163-cut-{t}'); assert_restore(cp,fresh); cuts[t]=cp; gz(d/f'cut{t}.json.gz',enc(cp).encode())
    ev={k:v[off[k]:] for k,v in vars(p).items() if isinstance(v,list)}; gz(d/'events.json.gz',enc(ev).encode())
    assert canon(ev)==ctx['events']; end=capture_checkpoint(p,run_id='161-end'); assert end==ctx['terminal']; gz(d/'end.json.gz',enc(end).encode())
    assert_restore(end,fresh); write_json(d/'status.json',dict(done=END+1,exact_terminal=True,exact_events=True,exact_states=True))
    return cuts

def arm(ctx,cuts,mode):
    spec=ctx['spec']; fresh=ctx['fresh']; pair=ctx['pair']; uid,child=pair; t0=spec['stride_cut'] if mode=='stride_off' else spec['writer_cut']; cp=cuts[t0]; p=assert_restore(cp,fresh); d=OUT/mode; d.mkdir(); gz(d/'preimage.json.gz',enc(cp).encode())
    if mode=='stride_off':
        assert p.delivery_stride[uid]==ctx['stride'] and p.nodes[uid].child==-1 and pair not in p.writer_handoffs and pair not in p.delivery_cursor
        del p.delivery_stride[uid]; cf=capture_checkpoint(p,run_id=cp['payload']['run_id']); checkpoint_delta(cp,cf,(),('delivery_stride',)); make=fresh
    else:
        assert p.writer_handoffs[pair]==dict(base=ctx['witness']['base'],word=tuple(ctx['witness']['word'])) and p.delivery_counts[pair]==1
        p.__class__=WriterConsumptionOffPool; p.scope_ablation={'pair':list(pair)}; p.scope_ablation_events=[]
        cf=capture_checkpoint(p,run_id=cp['payload']['run_id']); checkpoint_delta(cp,cf,('pool_class','pool_mro','profile_record'),(),('scope_ablation','scope_ablation_events')); make=lambda:fresh(WriterConsumptionOffPool)
    p=assert_restore(cf,make); gz(d/'start.json.gz',enc(cf).encode()); off={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}; done=0; first=None; max_filled=0; max_program=0
    with (d/'attempts.jsonl').open('x',buffering=1) as a,gzip.open(d/'states.jsonl.gz','wt') as z:
        for t in range(t0+1,END+1):
            if not any(n.live for n in p.nodes.values()): break
            a.write(enc(['attempt',t])+'\n'); p.step(t); a.write(enc(['done',t])+'\n'); done+=1; row=ns(p); z.write(enc([t,row])+'\n')
            if first is None and row!=ctx['states'][t]: first=t
            n=p.nodes.get(child)
            if n is not None and n.parent==uid:
                max_filled=max(max_filled,sum(v is not None for v in n.mem)); max_program=max(max_program,sum(v is not None for v in n.mem[48:]))
    ev={k:v[off[k]:] for k,v in vars(p).items() if isinstance(v,list)}; gz(d/'events.json.gz',enc(ev).encode()); end=capture_checkpoint(p,run_id=f'163-{mode}-end'); gz(d/'end.json.gz',enc(end).encode()); assert_restore(end,make)
    advances=[x for x in ev['delivery_events'] if x['kind']=='advance' and tuple(x['pair'])==pair]; births=[x for x in ev['events'] if x[0]=='BIRTH' and tuple(x[2:4])==pair]; born=births[0][1] if births else None
    child_writes=[x for x in ev['trace'] if born is not None and x['tick']>born and x['uid']==child and x['op']==2 and x['arg']%2==0]
    hits=[]
    for x in ev.get('scope_ablation_events',[]):
        if x['joint_address']==x['stride_address'] or x['joint_address'] is None: continue
        if x['trace_offset']>=len(p.trace): continue
        z=p.trace[x['trace_offset']]
        if (z['tick'],z['uid'],z['pc'],z['op'],z['arg'],z['child'],z['ptr'])==(x['tick'],uid,x['pc'],2,0,child,x['stride_address']) and any(a['tick']==x['tick'] and a['address']==x['stride_address'] for a in advances): hits.append(x)
    if mode=='stride_off': assert not advances and uid not in p.delivery_stride
    checks=[x for x in ev['copy_checks'] if x['writer']==uid and x['recipient']==child]
    real_src={x['ptr'] for x in checks if effective_source_address(x,p.trace) is not None}
    result=dict(mode=mode,done=done,cut=t0,first_node_difference=first,max_filled=max_filled,max_program=max_program,distinct_checks_with_effective_source=len(real_src),delivery_advances=len(advances),births=canon(births),child_write_slots=len(child_writes),scope_suppression_hits=len(hits),first_hit=canon(hits[0]) if hits else None,actual_target_write_slots=sum(x['uid']==uid and x['op']==2 and x['arg']%2==0 and x['child']==child for x in ev['trace']),descendant_delivery_consumption=sum(x['kind']=='advance' and x['pair'][0]==child for x in ev['delivery_events']),max_slots=max(Counter(x['tick'] for k in ('trace','flow_events') for x in ev[k]).values(),default=0))
    write_json(d/'status.json',result); return result

def run(ctx):
    assert not OUT.exists(); OUT.mkdir(); write_json(OUT/'preflight.json',ctx['report'])
    cuts=factual(ctx); results=[arm(ctx,cuts,k) for k in ('stride_off','writer_use_off')]
    assert END+1+sum(x['done'] for x in results)<=ctx['spec']['max_steps']
    write_json(OUT/'result.json',results)
    for f in OUT.rglob('attempts.jsonl'):
        gz(Path(str(f)+'.gz'),f.read_bytes()); f.unlink()
    # Original logical-name checksum convention (per-arm manifests).
    for d in (OUT/'fact',OUT/'stride_off',OUT/'writer_use_off'):
        lines=[]
        for f in sorted(d.iterdir()):
            n=f.name; b=f.read_bytes()
            if (n.endswith('.json.gz') and n!='events.json.gz') or n=='attempts.jsonl.gz': n=n[:-3]; b=gzip.decompress(b)
            lines.append(H(b)+'  '+n+'\n')
        (d/'SHA256SUMS').write_text(''.join(lines))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--preflight',action='store_true'); args=parser.parse_args()
    if not args.preflight: parser.error('Only --preflight is authorized; dynamic execution requires new A decision after D review.')
    print(enc(preflight()['report']))
