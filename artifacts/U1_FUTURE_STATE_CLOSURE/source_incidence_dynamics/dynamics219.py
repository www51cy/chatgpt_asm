"""Read-only source incidence evolution. No machine imports/steps.
Each transaction begins at an observed ALLOC; a first-fill/old-value continuity
check is required. Raw hashes alone do not prove complete machine trajectories.
"""
import argparse,csv,gzip,hashlib,json
from pathlib import Path
from collections import Counter,defaultdict
from evolution218 import H,C,rec,event_manifest,birth_program,save


def verify_named(root,names):
    m={line.split(None,1)[1].lstrip('*').removeprefix('./'):line.split(None,1)[0] for line in (root/'SHA256SUMS').read_text().splitlines() if line.strip()}
    for n in names:assert H((root/n).read_bytes())==m[n],(root,n)


def rankmap(writes,expected=None):
    # last-write and last-change assign each filled cell to a witnessed native
    # source event; None means source unverified, not an independent source.
    val={};last={};chg={};counts=Counter();values={};rows=[];k=Counter();first_full=None
    for t,addr,old,new,s,actual,ref in writes:
        if val.get(addr)!=old:raise ValueError(('old-value discontinuity',t,addr,val.get(addr),old))
        if s is not None:
            if s in values and values[s]!=new:raise ValueError(('inconsistent source value',s))
            values[s]=new
        r0=len(counts);c0=len(val);unknown0=sum(x is None for x in last.values());p=last.get(addr)
        removal=int(p is not None and counts[p]==1)
        if p is not None:
            counts[p]-=1
            if not counts[p]:del counts[p]
        addition=int(s is not None and s not in counts)
        if s is not None:counts[s]+=1
        last[addr]=s
        if old!=new or old is None:chg[addr]=s
        val[addr]=new
        r1=len(counts);c1=len(val);unknown1=sum(x is None for x in last.values())
        assert r1-r0==addition-removal and c1-c0==int(old is None)
        assert counts==Counter(s for s in last.values() if s is not None)
        assert all(values[x]==val[a] for a,x in last.items() if x is not None)
        assert all(values[x]==val[a] for a,x in chg.items() if x is not None)
        k['writes']+=1;k['first_fill']+=c1-c0;k['changed_overwrite']+=old is not None and old!=new;k['same_value']+=old==new
        k['source_verified']+=s is not None;k['rank_up']+=r1>r0;k['rank_down']+=r1<r0;k['rank_same']+=r1==r0
        k['same_value_rank_up']+=old==new and r1>r0;k['same_value_rank_down']+=old==new and r1<r0
        k['same_value_rank_up_both_known']+=old==new and r1>r0 and p is not None and s is not None
        k['same_value_rank_down_both_known']+=old==new and r1<r0 and p is not None and s is not None
        k['same_value_rebind']+=old==new and p!=s and p is not None and s is not None
        k['fill_reused_source']+=old is None and s is not None and not addition
        k['max_rank']=max(k['max_rank'],r1)
        k['max_fanout']=max(k['max_fanout'],max(counts.values(),default=0))
        if c1==44 and first_full is None:first_full=t
        rows.append([t,addr,old,new,C(s),C(p),int(actual),ref,c0,c1,r0,r1,unknown0,unknown1,addition,removal])
    if expected is not None:assert [val.get(a) for a in range(48,92)]==list(expected)
    k.update(final_coverage=len(val),final_known_rank=len(counts),final_unknown=sum(x is None for x in last.values()),final_change_rank=len(set(x for x in chg.values() if x is not None)),final_change_unknown=sum(x is None for x in chg.values()),final_max_fanout=max(counts.values(),default=0),last_change_source_differences=sum(last[a]!=chg[a] for a in val))
    return k,rows,first_full


def recent_transactions(E,run):
    T=rec(E,'trace')[1];P=rec(E,'provenance')[1];Q=rec(E,'copy_checks')[1];V=rec(E,'events')[1]
    if rec(E,'provenance')[0]!=rec(E,'copy_checks')[0] or len(P)!=len(Q):return [],'unaligned'
    if any(tuple(p.get(k) for k in ('writer','recipient','tick','ptr','instruction_pc'))!=tuple(q.get(k) for k in ('writer','recipient','tick','ptr','pc')) for p,q in zip(P,Q)):return [],'unaligned'
    tr=defaultdict(list);by=defaultdict(list);allw=defaultdict(list)
    for i,z in enumerate(T):
        if all(k in z for k in ('uid','tick','pc','op','ptr')):tr[tuple(z[k] for k in ('uid','tick','pc','op','ptr'))].append((i,z))
    for i,(p,q) in enumerate(zip(P,Q)):
        if p['ptr']<48:continue
        allw[p['recipient']].append((p['tick'],p['writer']))
        if p.get('selfwrite'):continue
        s=q.get('source');key=None
        if isinstance(s,dict) and {'tick','op','pc','ptr','value'}<=s.keys() and s['op'] in (1,6) and s['value']==p['new'] and p.get('source_value')==p['new']:
            sk=(p['writer'],s['tick'],s['pc'],s['op'],s['ptr']);src=tr[sk]
            dest=[(j,z) for j,z in tr[(p['writer'],p['tick'],p['instruction_pc'],2,p['ptr'])] if z.get('arg')==0 and z.get('child')==p['recipient'] and z.get('reg')==p['new']]
            if len(src)==1 and len(dest)==1 and src[0][0]<dest[0][0]:key=sk
        by[p['writer'],p['recipient']].append((p['tick'],p['ptr'],p['old'],p['new'],key,q.get('actual_read',False),f"provenance:{rec(E,'provenance')[0]+i}"))
    B={x[3]:x for x in V if x[0]=='BIRTH'};A=[x for x in V if x[0]=='ALLOC'];result=[]
    for a in A:
        _,at,u,v=a[:4];b=B.get(v);bt=b[1] if b else None;w=birth_program(b) if b else None
        if b and (b[2]!=u or w is None):continue
        ws=[x for x in by[u,v] if x[0]>=at and (bt is None or x[0]<=bt)]
        # Do not silently attribute writes by a different parent or pending selfwrite.
        if any(t>=at and (bt is None or t<=bt) and writer!=u for t,writer in allw[v]):continue
        result.append((run,u,v,at,bt,w,ws))
    return result,'aligned'


def earlier(root):
    d=root/'artifacts/NL54R6';s=d/'successor_nl53'
    verify_named(d,['transaction_edges.csv','transaction_summary.json','program_fill_cycles.csv'])
    verify_named(s,['transaction_edges.jsonl','transaction_summary.json','result.json','preflight.json'])
    verify_named(d/'protection_diagnostic',['verified_results.json','formal_results.json','RUN.md'])
    rr=list(csv.DictReader((d/'transaction_edges.csv').open()));summary=json.load((d/'transaction_summary.json').open())
    rd={tuple(int(z[k]) for k in ('writer','source_tick','source_pc','source_op','source_address')):int(z['source_value']) for z in rr if z['edge']=='source_read'}
    w=[];n=0
    for z in rr:
        if z['edge']!='write_child' or z['outcome']=='failed_no_child':continue
        n+=1
        if int(z['address'])<48:continue
        key=tuple(int(z[k]) for k in ('writer','source_tick','source_pc','source_op','source_address'));new=int(z['value_json']);assert rd[key]==new and key[1]<int(z['tick'])
        w.append((int(z['tick']),int(z['address']),json.loads(z['old_json']),new,key,json.loads(z['details_json'])['same_address_actual_read'],z['evidence']))
    assert n==summary['successful_child_writes']==500
    b=summary['seal_and_birth'][0];yield ('NL54R6/UID41_original_restored',41,42,summary['alloc_tick'],b[1],b[5][48:],w)
    rr=[json.loads(l) for l in (s/'transaction_edges.jsonl').open()];s2=json.load((s/'transaction_summary.json').open());rd={}
    for z in rr:
        if z['edge']=='read_or_load':
            x=z.get('reg_source');n=z['native']
            if x and x['tick']==z['tick']:rd[(n['uid'],x['tick'],x['pc'],x['op'],x['ptr'])]=x['value']
    w=[];n=0
    for z in rr:
        if z['edge']!='successful_child_write':continue
        n+=1;p=z['native'];a=p['address'];new=p['write_value'];x=z.get('reg_source');key=None
        if a<48:continue
        if x:
            k=(p['writer'],x['tick'],x['pc'],x['op'],x['ptr'])
            if rd.get(k)==new and x['value']==new and x['tick']<p['tick']:key=k
        w.append((p['tick'],a,p['old_value'],new,key,p['actual_read'],z['evidence']))
    assert n==1717
    b=s2['birth'];assert json.load((s/'result.json').open())['historical_fingerprint_verified']==False
    yield ('NL54R6/UID42_NL53_restored',42,43,s2['allocations'][0]['tick'],b['tick'],b['slots'][3][48:],w)


def main(root,old,out):
    out.mkdir(parents=True,exist_ok=True);summary=[];steps=[];rejected=[];keys={};inventory=[];tot=Counter();cases=[]
    def consume(row):
        run,u,v,at,bt,w,ws=row
        try:k,rows,full=rankmap(ws,w)
        except (ValueError,AssertionError) as e:rejected.append([run,u,v,at,bt,str(e)]);return
        key=H(C([u,v,at,bt,w,[x[:6] for x in ws]]).encode())
        first=keys.setdefault(key,run);unique=int(first==run and not any(x[0]==key for x in summary))
        summary.append([key,run,u,v,at,bt,full,unique,*[k[f] for f in fields]])
        if unique:
            tot.update(k);steps.extend([[key,run,u,v,*x] for x in rows]);cases.append((key,run,u,v,at,bt,k))
    fields=['writes','first_fill','changed_overwrite','same_value','source_verified','rank_up','rank_down','rank_same','same_value_rank_up','same_value_rank_down','same_value_rank_up_both_known','same_value_rank_down_both_known','same_value_rebind','fill_reused_source','max_rank','max_fanout','final_coverage','final_known_rank','final_unknown','final_change_rank','final_change_unknown','final_max_fanout','last_change_source_differences']
    for p in sorted(root.rglob('events.json.gz')):
        raw=gzip.decompress(p.read_bytes());st,_=event_manifest(root,p,raw);run=str(p.parent.relative_to(root))
        if st!='PASS':inventory.append([run,st,0]);continue
        rows,status=recent_transactions(json.loads(raw),run);inventory.append([run,status,len(rows)])
        for row in rows:consume(row)
    for row in earlier(old):consume(row)
    save(out,'transaction_dynamics219.csv',['projection_sha','archive','parent','child','alloc_tick','birth_tick','first_program_full_tick','unique',*fields],summary)
    save(out,'write_transitions219.csv',['projection_sha','archive','parent','child','tick','cell','old','new','source','previous_source','actual_same_address_read','reference','coverage_before','coverage_after','rank_before','rank_after','unknown_before','unknown_after','new_group','retired_group'],steps)
    save(out,'rejected219.csv',['archive','parent','child','alloc_tick','birth_tick','reason'],rejected)
    save(out,'inventory219.csv',['archive','status','candidate_transactions'],inventory)
    # independent finite-state verification of algebra over assignments with up to 3 cells, 3 known sources + unknown/blank.
    import itertools
    checks=0
    for a in itertools.product(range(-2,3),repeat=3):
        # -2 blank, -1 unverified, 0..2 known
        for j,s in itertools.product(range(3),range(-1,3)):
            B=Counter(x for x in a if x>=0);r=len(B);p=a[j];lost=int(p>=0 and B[p]==1)
            if p>=0:B[p]-=1
            if p>=0 and B[p]==0:del B[p]
            gained=int(s>=0 and s not in B);a1=list(a);a1[j]=s
            assert len(set(x for x in a1 if x>=0))-r==gained-lost;checks+=1
    selected=[(run,u,v,at,bt,dict(k)) for _,run,u,v,at,bt,k in cases if run.startswith('NL54R6') or run=='coexisting_branch_condition/run200']
    succ=[k for _,_,_,_,_,bt,k in cases if bt is not None];pend=[k for _,_,_,_,_,bt,k in cases if bt is None]
    d={'transactions':len(summary),'distinct_projections':len(cases),'distinct_complete_birth':len(succ),'distinct_no_observed_birth':len(pend),'rejected':len(rejected),'rank_identity_exhaustive':checks,'sum_over_distinct':dict(tot),'birth_final_rank_histogram':dict(Counter(k['final_known_rank'] for k in succ)),'no_observed_birth_final_rank_histogram':dict(Counter(k['final_known_rank'] for k in pend)),'selected':selected,'limits':'event projections, not independent samples; no observed birth is not eventual failure; known-source rank is fixed-path algebraic rank, not number of functional mechanisms or physical degrees of freedom; earlier NL53 restored history identity OPEN; only observed allocated transactions with old-value continuity and matching birth program.'}
    (out/'verified219.json').write_text(C(d)+'\n');print(json.dumps({k:v for k,v in d.items() if k!='selected'},indent=2));print('early',json.dumps([x for x in selected if x[0].startswith('NL54')],indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('events',type=Path);ap.add_argument('early',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.events,a.early,a.out)
