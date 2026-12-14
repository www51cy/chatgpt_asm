"""Zero-step reconciliation of the fixed §224 suffix and both archived controls."""
from run224 import T,F,O,A,S,P,H,exact,load,row,C,Base,load_end,preflight
from checkpoint import _decode,_canonical_bytes
import csv,gzip,json,collections
from asm_core._bootstrap.isa import decode_code

def write(name,rows,fields):
    with (T/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def native(e):return json.loads(json.dumps({k:v for k,v in e.items() if isinstance(v,list)}))
def state_rows(paths):
    for path in paths:
        with gzip.open(path,'rt') as f:
            for line in f:yield json.loads(line)
def main():
    a,b,h=preflight();proto=json.loads((T/'PREREG224.json').read_text());assert a['sha256']==proto['start_checkpoint'] and b['sha256']==proto['base_checkpoint'] and _canonical_bytes(a)==_canonical_bytes(load(O/'start.json.gz'))
    bounds=proto['bounds'];seg=[];prev=a
    for i,(start,end) in enumerate(zip(bounds,bounds[1:])):
        d=O/f'seg{i:02d}'; cp=load_end(d);assert _canonical_bytes(prev)==_canonical_bytes(load(d/'start.json.gz'));assert cp['payload']['next_tick']==end
        exact(cp,C);prev=cp;seg.append(dict(segment=i,start=start,end=end,steps=end-start,checkpoint=cp['sha256']))
    p=exact(prev,C);n=native(_decode(prev['payload']['pool_state']));old=load(A/'events.json.gz');old223=native(_decode(load_end(S/'seg05')['payload']['pool_state']));prefix=native(_decode(a['payload']['pool_state']))
    for k,v in prefix.items():
        if isinstance(v,list):assert n[k][:len(v)]==v
    rt=list(state_rows([O/f'seg{i:02d}/states.jsonl.gz' for i in range(3)]));r0=[r for r in state_rows([A/'states.jsonl.gz']) if 16384<=r[0]<22132];r223=[r for r in state_rows([S/f'seg{i:02d}/states.jsonl.gz' for i in (4,5)]) if 16384<=r[0]<22132]
    assert r0==r223 and len(rt)==len(r0)==5748 and rt[-1][1]==row(p)
    rr=[];counts=collections.Counter();first=None;total_nodes=0
    for (t,x),(t1,y) in zip(r0,rt):
        assert t==t1;xx={r[0]:r for r in x};yy={r[0]:r for r in y};dif=sorted(k for k in xx.keys()|yy.keys() if xx.get(k)!=yy.get(k));counts.update(dif);total_nodes+=len(y)
        if dif and first is None:first=t
        rr.append(dict(tick=t,equal=int(not dif),different_uids=';'.join(map(str,dif)),control_nodes=len(x),candidate_nodes=len(y)))
    assert first==16933
    # Verify both native supplier events, original child product and composite selfwrite.
    rec,=n['cross_source_events'];assert rec['tick']==16933 and rec['result']==1 and rec['word_after']==[2,0,1,1]
    q,=[q for q in n['copy_checks'] if (q['tick'],q['writer'],q['recipient'],q['ptr'])==(rec['tick'],rec['uid'],rec['uid'],rec['ptr'])];assert q['source']['feedback_product']=={k:v for k,v in rec.items() if k!='word_after'} and not q['actual_read']
    assert rec['product'] in n['provenance'] and rec['product'] in old['provenance'];assert rec['product']['tick']<rec['source']['tick']<rec['tick']
    # The first operand is itself derived from a real earlier program selfwrite.
    root,=[w for w in n['selfwrites_all'] if (w['tick'],w['writer'],w['ptr'],w['old'],w['new'],w['changed'])==(16579,2,79,0,2,1)]
    assert root in old['selfwrites_all'] and rec['product_source']['ptr']==79 and rec['product_source']['tick']==16924 and rec['product_source']['value']==root['new']
    for ev in (n,old):
        assert not any(w['writer']==2 and w['ptr']==79 and w['changed'] and 16579<w['tick']<=16924 for w in ev['selfwrites_all'])
        assert not any(w['uid']==2 and w['address']==79 and w['changed'] and 16579<=w['tick']<=16924 for w in ev['generic_writes'])
        assert not any(w['recipient']==2 and w['ptr']==79 and w['changed'] and not w['selfwrite'] and 16579<=w['tick']<=16924 for w in ev['provenance'])
    assert not any(w['writer']==2 and w['ptr']==82 and w['changed'] and 16933<w['tick']<=17287 for w in n['selfwrites_all'])
    assert not any(w['uid']==2 and w['address']==82 and w['changed'] and 16933<=w['tick']<=17287 for w in n['generic_writes'])
    assert not any(w['recipient']==2 and w['ptr']==82 and w['changed'] and not w['selfwrite'] and 16933<=w['tick']<=17287 for w in n['provenance'])
    # Compare source-fed real program writes, not trace reg at READ/LOAD (pre-slot reg).
    def chain(e):
        out=[]
        for q in e['copy_checks']:
            s=q.get('source') or {}
            if not (16933<s.get('tick',-1)<22132 and s.get('op')==6 and s.get('pc')==8 and q['writer']==2 and q['recipient']==3 and q['tick']<22132):continue
            tr,=[r for r in e['trace'] if (r['tick'],r['uid'],r['pc'],r['op'],r['ptr'])==(s['tick'],2,8,6,s['ptr'])]
            w,=[r for r in e['trace'] if (r['tick'],r['uid'],r['pc'],r['op'],r['ptr'],r['child'],r['arg'],r['reg'])==(q['tick'],2,q['pc'],2,q['ptr'],3,0,s['value'])]
            pv,=[z for z in e['provenance'] if (z['tick'],z['writer'],z['recipient'],z['ptr'],z['instruction_pc'])==(q['tick'],2,3,q['ptr'],q['pc'])];assert pv['new']==s['value']
            out.append(dict(source_tick=s['tick'],write_tick=q['tick'],address=q['ptr'],effective_source=tr['arg'] if tr['arg']!=8 else tr['ptr'],value=s['value'],changed=pv['changed']))
        return out
    c0,c1=chain(old),chain(n);assert [(r['source_tick'],r['write_tick'],r['address']) for r in c0]==[(r['source_tick'],r['write_tick'],r['address']) for r in c1];routes=[]
    for x,y in zip(c0,c1):routes.append(dict(source_tick=x['source_tick'],write_tick=x['write_tick'],address=x['address'],control_source=x['effective_source'],candidate_source=y['effective_source'],control_value=x['value'],candidate_value=y['value'],control_changed=x['changed'],candidate_changed=y['changed']))
    assert len(routes)==11
    births=[];formation=[];arms=[]
    for tag,e in [('control',old),('candidate',n)]:
        bs=[x for x in e['events'] if x[0]=='BIRTH' and 16384<=x[1]<22132]
        for x in bs:births.append(dict(arm=tag,tick=x[1],parent=x[2],child=x[3],generation=x[4],program=''.join(map(str,x[5]))))
        ws=[w for w in e['selfwrites_all'] if w['changed'] and w['ptr']>=48 and 16384<=w['tick']<22132]
        for w in ws:formation.append(dict(arm=tag,tick=w['tick'],uid=w['writer'],address=w['ptr'],old=w['old'],new=w['new']))
        changed=[w for w in e['provenance'] if w['changed'] and not w['selfwrite'] and w['ptr']>=48 and 16384<=w['tick']<22132]
        arms.append(dict(arm=tag,births=len(bs),selfwrites=len(ws),changed_child_program=len(changed),producer_pairs=dict((f'{u}->{v}',ct) for (u,v),ct in sorted(collections.Counter((w['writer'],w['recipient']) for w in changed).items()))))
    a0=next(x for x in births if x['arm']=='control' and x['child']==3);a1=next(x for x in births if x['arm']=='candidate' and x['child']==3)
    difs=[48+i for i,(x,y) in enumerate(zip(a0['program'],a1['program'])) if x!=y]
    m=[]
    for tag,rows in [('control',r0[-1][1]),('candidate',rt[-1][1])]:
        for r in rows:
            for i,v in enumerate(r[3]):m.append(dict(arm=tag,uid=r[0],parent=r[1],live=int(r[5]),address=i,value=v))
    # Count actual native execution and downstream selfwrite with first new LOAD4 receipt.
    l0=[r for r in old['trace'] if r['uid']==2 and r['pc']==8 and r['op']==6 and 16933<r['tick']<22132];l1=[r for r in n['trace'] if r['uid']==2 and r['pc']==8 and r['op']==6 and 16933<r['tick']<22132];assert len(l0)==len(l1)==12
    q0,=[q for q in old['copy_checks'] if (q['tick'],q['writer'],q['recipient'],q['ptr'])==(17288,2,2,87)];q1,=[q for q in n['copy_checks'] if (q['tick'],q['writer'],q['recipient'],q['ptr'])==(17288,2,2,87)];assert q0['source']['tick']==q1['source']['tick']==17287 and q0['source']['value']==0 and q1['source']['value']==2
    for name,data in [('segments224.csv',seg),('row_comparison224.csv',rr),('routes224.csv',routes),('births224.csv',births),('formations224.csv',formation),('matrix224.csv',m)]:write(name,data,list(data[0]))
    z=dict(root_selfwrite=root,scope='fixed 16384..22132 matched engineering suffix, not natural original-opening acceptance; no D audit',confirmed_ticks=len(rt),complete_segments=len(seg),attempt_done=2*len(rt),control_rows_match_223=5748,first_node_difference=first,different_ticks=sum(not r['equal'] for r in rr),node_difference_rows=dict(counts),candidate_node_rows=total_nodes,receipt=rec,arms=arms,actual_loads=[len(l0),len(l1)],same_slot_child_products=len(routes),changed_product_values=sum(r['control_value']!=r['candidate_value'] for r in routes),changed_products_control=sum(r['control_changed'] for r in routes),changed_products_candidate=sum(r['candidate_changed'] for r in routes),next_selfwrite=dict(tick=17288,source_tick=17287,control_value=0,candidate_value=2),uid3_birth_program_diff=difs,uid3_birth_54_61=[[a0['program'][6],a0['program'][13]],[a1['program'][6],a1['program'][13]]],endpoint=prev['sha256'],segments=seg)
    (T/'verified224.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print(json.dumps(z,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
