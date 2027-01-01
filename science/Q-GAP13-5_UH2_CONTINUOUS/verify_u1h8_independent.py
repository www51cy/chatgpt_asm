#!/usr/bin/env python3
"""D: static archive audit only; never calls a candidate or frozen transition."""
import collections, gzip, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DIR=next((ROOT/'artifacts').glob('U1H8_*'))
sys.path[:0]=[str(ROOT/'bases/U1-R/src'),str(DIR/'candidate')]
sys.dont_write_bytecode=True
from u1r import state as st, relations as rel
import candidate_mrr1 as cand
def image(r):
    return json.loads(json.dumps(dict(actor=r.actor,address=r.address,word=r.word,kind=r.kind,reads=r.reads,writes=r.writes)))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def scan():
    p=ROOT/'artifacts/U1_R_G1/world.jsonl.gz'
    g=[json.loads(l) for l in gzip.open(p,'rt')]
    counts=collections.Counter(); excluded=collections.Counter(); losses=collections.Counter(); profiles=collections.Counter()
    cs=[]; guards=[]; old_program_changes=[]
    for i,(op,e) in enumerate(zip(g,g[1:])):
        b=op['image']['base']; t=e['tick']
        if (b['profile'],b['tick'])!=(e['profile'],t):
            excluded['profile_or_tick']+=1; continue
        if not st.legal(tuple(map(tuple,b['rows'])),t) or not st.legal(tuple(map(tuple,op['image']['history'])),t):
            excluded['illegal_opening_or_history']+=1; continue
        if e['status']!='COMMIT': excluded['not_commit']+=1; continue
        counts['events']+=1; profiles[e['profile']]+=1
        X=tuple(map(tuple,e['pre_rel'])); H=tuple(map(tuple,e['history']))
        active=tuple(e['active']); occ=tuple(e['occupied'])
        keys=[(j,k) for j in active for k in range(48 if e['profile']=='compat' else 0,92,4)]
        def derive(rows):
            rs={}; aud={}
            for j,k in keys:
                a={}; r=rel.derive(rows,j,k,t,occ,active,audit=a)
                aud[j,k]=a
                if r is not None: rs[j,k]=r
            return rs,aud
        old,oa=derive(X)
        assert [image(r) for r in old.values()]==e['offered'],i
        delta={(j,k) for j in range(st.C) for k in range(102) if H[j][k]!=X[j][k]}
        elig=[r for r in old.values() if r.writes and (set(dict(r.reads))|{(r.actor,st.E)})&delta]
        Y,acc,conf,status=rel._compose_derived(X,elig,t)
        assert [image(r) for r in acc]==e['accepted'] and status==e['status'],i
        assert list(map(list,Y))==e['image']['base']['rows'],i
        counts['verified_first_pass']+=1
        changed={(j,k) for j in range(st.C) for k in range(st.M,st.BORN) if X[j][k]!=Y[j][k]}
        counts['material_events']+=bool(changed)
        counts['material_fields']+=len(changed)
        program=[(j,k,X[j][k],Y[j][k]) for j,k in sorted(changed) if k>=st.M+48]
        if program:old_program_changes.append([i,t,e['profile'],program])
        new,na=derive(Y)
        counts['old_offers']+=len(old);counts['new_offers']+=len(new);counts['first_accepted']+=len(acc)
        counts['new_keys']+=len(set(new)-set(old))
        for k in set(old)&set(new):
            counts['changed_word']+=old[k].word!=new[k].word
            counts['changed_kind']+=old[k].kind!=new[k].kind
            counts['changed_writes']+=old[k].writes!=new[k].writes
        for k in set(old)-set(new): losses[na[k]['reason']]+=1
        touches=[(j,k) for j,k in keys if any((j,st.M+a) in changed for a in range(k,k+4))]
        counts['touch_events']+=bool(touches)
        for j,k in touches:
            preword=X[j][st.M+k:st.M+k+4]; postword=Y[j][st.M+k:st.M+k+4]
            opcode=3*postword[0]+postword[1]
            guards.append(dict(opening=i,tick=t,actor=j,address=k,preword=preword,postword=postword,
                               pre_status=X[j][st.S],post_status=Y[j][st.S],pre_reason=oa[j,k]['reason'],
                               post_reason=na[j,k]['reason'],post_opcode=opcode,
                               syntactically_supported=3 not in postword and opcode in (0,1,2,3,4,5,6)))
        writers=collections.defaultdict(list)
        for r in acc:
            for f,v in r.writes:writers[f].append((r.actor,r.address,v))
        first={(r.actor,r.address) for r in acc}
        entries=[]
        for key,r in new.items():
            if key in first or not r.writes:continue
            read=dict(r.reads); impacted=changed & read.keys() & writers.keys()
            if not impacted:continue
            if any((writers[f] and any(v!=read[f] for _,_,v in writers[f])) if f in writers else X[f[0]][f[1]]!=read[f] for f in read):continue
            actual=impacted & dict(na[key]['consumed']).keys()
            effect=[(f,Y[f[0]][f[1]],v) for f,v in r.writes if Y[f[0]][f[1]]!=v]
            entries.append(r)
            cs.append(dict(opening=i,tick=t,actor=key[0],address=key[1],kind=r.kind,actual_changed_reads=sorted(actual),old_only_changed_reads=sorted(impacted-actual),effect=effect,old_writes=old[key].writes if key in old else None,new_writes=r.writes))
        if entries:
            union=collections.defaultdict(set)
            for r in (*acc,*entries):
                for f,v in r.writes:union[f].add(v)
            conflicts=[f for f,v in union.items() if len(v)>1]
            assert not conflicts,(i,conflicts)
            final=st.patch(X,{f:next(iter(v)) for f,v in union.items()})
            assert st.legal(final,t),i
            counts['candidate_union_legal_events']+=1
    return dict(g1_sha=sha(p),records=len(g),excluded=dict(excluded),profiles=dict(profiles),counts=dict(counts),lost_offer_reasons=dict(losses),word_touches=guards,first_pass_program_changes=old_program_changes,candidates=cs)
def provenance():
    # Pure declared relation graph; not a reachable native event. P and Q
    # co-produce one field; P disappears after conflict on another field.
    X={(0,9):0,(0,10):0,(0,11):0}
    def rd(f,v,source,ps=()):return dict(field=list(f),value=v,source=source,producers=list(ps))
    def e(id,stage,reads,writes):return dict(id=id,stage=stage,reads=reads,writes=[[list(f),v] for f,v in writes])
    f=(0,9);g=(0,10);h=(0,11)
    P=e('P',1,[rd(f,0,'pre')],[(f,1),(g,1)])
    Q=e('Q',1,[rd(f,0,'pre')],[(f,1)])
    C=e('C',2,[rd(f,1,'rel',['P','Q'])],[(h,1)])
    index={f:['P','Q'],g:['P']}
    D=e('D',2,[rd(f,1,'rel',['P','Q']),rd(g,1,'rel',['P'])],[(g,2)])
    before=cand.validate_rooted_provenance([P,Q,C,D],X,index)
    conflicts={g}
    survivors=[z for z in [P,Q,C,D] if not any(tuple(k) in conflicts for k,v in z['writes'])]
    assert [z['id'] for z in survivors]==['Q','C']
    after=cand.validate_rooted_provenance(survivors,X,index)
    assert before['ok'] and not after['ok'] and any(z['reason']=='dangling_producer' for z in after['violations'])
    # Candidate runtime's any-survives propagation allows C, while validator
    # requires all declared producers. Runtime validation is diagnostic only.
    any_survives=any(pid in {'Q','C'} for pid in C['reads'][0]['producers'])
    assert any_survives
    return dict(graph_only=True,before=before,after=after,conflict_field=list(g),rejected=['P','D'],survivors=['Q','C'],any_survives=any_survives,
                validator_result_not_enforced_in_evolve=True)
def main():
    out=dict(reviewed='8f2785f3a7e7323f50930f97adfb832c8067fdb3',machine_transitions=0,
             independent_scan=scan(),provenance_counterexample=provenance())
    path=Path(__file__).with_name('U1H8_INDEPENDENT_AUDIT_RESULT.json')
    path.write_text(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
