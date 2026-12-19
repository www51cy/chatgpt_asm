"""Reproject previously sealed §209/210 causal arms and NL54-R6 diagnostic.
Only decode relevant checkpoint fields and read existing raw data; no dynamics.
"""
import argparse,json,gzip
from pathlib import Path
from dynamics219 import rankmap,recent_transactions,verify_named
from evolution218 import H,C,save,rec,event_manifest

def decode(v):
    if not isinstance(v,dict) or '__asm_type__' not in v:return v
    k=v['__asm_type__'];a=v.get('items',[])
    if k=='dict':return {decode(x):decode(y) for x,y in a}
    if k in ('list','tuple'):return [decode(x) for x in a]
    raise ValueError(k)

def readcp(p):
    cp=json.load(gzip.open(p,'rt'));assert H(C(cp['payload']).encode())==cp['sha256'];return cp

def extract(cp,key):
    return decode(dict(cp['payload']['pool_state']['items'])[key])
def nodes(cp):return {v['uid']:v for v in map(decode,cp['payload']['nodes'])}
def member(root,rel):
    m={line.split(None,1)[1].lstrip('*'):line.split(None,1)[0] for line in (root/'SHA256SUMS').read_text().splitlines() if line.strip()};p=root/rel
    b=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes());assert H(b)==m[rel],(root,rel);return b

def main(root,old,out):
    out.mkdir(exist_ok=True,parents=True)
    base=root/'coexisting_branch_condition/run200/events.json.gz';E0=json.load(gzip.open(base,'rt'));assert event_manifest(base.parent,base,gzip.decompress(base.read_bytes()))[0]=='PASS'
    fields=['events','provenance','copy_checks','trace'];arms=[];trans=[];factor=[];start_nodes={}
    for sec,d,anames,parent,child,cut,end in [(209,'productive_supplier_writer/run209',['both','supplier_revert','writer_revert','both_revert'],2,3,17289,20008),(210,'productive_relation_reception/run210',['keep','restore54','restore61','restore_both'],3,4,20008,20556)]:
        run=root/d;vals=[];common_pending=None
        for arm in anames:
            a=run/arm;member(run,arm+'/start.json');start=readcp(a/'start.json.gz');assert start['payload']['next_tick']==cut
            E={k:extract(start,k) for k in fields};assert all(E[k]==rec(E0,k)[1][:len(E[k])] for k in fields), (sec,arm,'prefix mismatch')
            prev=start;segct=0
            for s in sorted(a.glob('seg*')):
                for name in ['start.json','end.json','events.json','SHA256SUMS','status.json']:
                    member(run,arm+'/'+s.name+'/'+name)
                for name in ['start.json','end.json','events.json']:member(s,name)
                startseg=readcp(s/'start.json.gz');assert startseg==prev
                seg=json.load(gzip.open(s/'events.json.gz','rt'));last=readcp(s/'end.json.gz');status=json.load((s/'status.json').open())
                assert status['state']=='COMMITTED' and status['start_checkpoint']==prev['sha256'] and status['end_checkpoint']==last['sha256'] and status['start']==prev['payload']['next_tick'] and status['end']==last['payload']['next_tick']
                for k in fields:
                    offset,rows=rec(seg,k);assert offset==len(E[k]);E[k].extend(rows);assert E[k]==extract(last,k)
                prev=last;segct+=1
            assert prev['payload']['next_tick']==end
            ns=nodes(start);ne=nodes(prev);pending=ns.get(child);target=ne.get(child)
            if sec==209:
                assert pending and not pending['live'];mm=pending['mem'];common_pending=mm if common_pending is None else common_pending;assert common_pending==mm
            if sec==210:assert pending is None
            alloc=[z for z in E['events'] if z[0]=='ALLOC' and z[2:4]==[parent,child]];birth=[z for z in E['events'] if z[0]=='BIRTH' and z[2:4]==[parent,child]]
            result,status=recent_transactions(E,arm);assert status=='aligned'
            rows=[r for r in result if r[1:3]==(parent,child)]
            assert len(rows)==len(alloc)<=1 and len(birth)<=1
            if rows:
                w=rows[0][-1];prior=[x for x in w if x[0]<cut]
                # Explicitly compare material reconstruction at cut and end to checkpoint.
                if prior:
                    k0,_,_=rankmap(prior);m0={x[1]:x[3] for x in prior};assert pending and [m0.get(j) for j in range(48,92)]==pending['mem'][48:]
                else:k0,_,_=rankmap([]);assert pending is None or all(x is None for x in pending['mem'][48:])
                k,wr,full=rankmap(w,rows[0][-2]);m={x[1]:x[3] for x in w};assert target and [m.get(j) for j in range(48,92)]==target['mem'][48:]
            else:
                assert not alloc and not birth
                k0,_,_=rankmap([]);k,wr,full=rankmap([]);assert sec==210
            for x in wr:
                if x[0]>=cut:trans.append([sec,arm,*x])
            # Count only the actual focal parent's child. Reuse by a different parent is not its production.
            coverage=sum(x is not None for x in target['mem']) if alloc and target else 0
            vals.append([coverage,k['final_coverage'],k['final_known_rank'],k['final_change_rank'],len(birth)])
            arms.append([sec,arm,cut,end,segct,len(alloc),len(birth),k0['final_coverage'],k0['final_known_rank'],k['final_coverage'],k['final_known_rank'],k['final_change_rank'],k['writes']-k0['writes'],k['first_fill']-k0['first_fill'],k['same_value_rebind']-k0['same_value_rebind'],k['rank_down']-k0['rank_down'],coverage,full,prev['sha256']])
        for i,k in enumerate(['full_material_coverage','program_coverage','last_write_known_rank','last_change_known_rank','birth']):
            y=[v[i] for v in vals];factor.append([sec,k,*y,y[0]-y[1]-y[2]+y[3]])
    save(out,'matched_arms219.csv',['section','arm','cut','end','segments','alloc','birth','start_program_coverage','start_rank','end_program_coverage','end_rank','end_last_change_rank','suffix_program_writes','suffix_new_cells','suffix_same_value_rebinds','suffix_rank_decreases','all_92_parent_specific_coverage','first_program_full_tick','terminal_checkpoint_sha'],arms)
    save(out,'matched_transitions219.csv',['section','arm','tick','cell','old','new','source','previous_source','actual_same_address_read','reference','coverage_before','coverage_after','rank_before','rank_after','unknown_before','unknown_after','new_group','retired_group'],trans)
    save(out,'factorial_rank219.csv',['section','outcome','y11','restore_first','restore_second','restore_both','interaction'],factor)
    # Earlier seven-arm result is a previously audited derived summary, not a rerun.
    p=old/'artifacts/NL54R6/protection_diagnostic';verify_named(p,['verified_results.json','formal_results.json','RUN.md']);D=json.load((p/'verified_results.json').open());assert not D['historical_nl53_fingerprint_verified'] and D['restored_trajectory_only'];R=[]
    for name,v in sorted(D['arms'].items()):
        raw=json.loads(v['first_pc3']['raw_word']);op=3*raw[0]+raw[1];effective=json.loads(v['first_pc3']['effective']);assert effective['op']==op
        h=v['endpoint_holes'];W=v['last_hole_writes_to_addr60'];y=int(v['Y']);assert h['636430']==1 and h['636431']==1-y and len(W)==y and len(v['births'])==y
        if y:
            q=W[0]['record'];assert (q['source_tick'],q['tick'],q['source_address'],q['address'],q['write_value'])==(636428,636431,60,60,0)
        R.append([name,''.join(map(str,raw)),op,636395,h['636430'],h['636431'],len(W),y,v['terminal_sha256']])
    save(out,'earlier_causal_gate219.csv',['arm','actual_word','actual_op','first_pc3_tick','holes_before_last_write','holes_after_last_write','actual_last_hole_write','birth','terminal_sha'],R)
    print('matched',arms);print('factor',factor);print('earlier',R)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('early',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.root,a.early,a.out)
