"""Matched causal withdrawal of the two screen/holdout newly productive writes."""
import sys,pathlib,json,gzip,collections
from dataclasses import replace
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_formation_integration import real
from verify_expression_formation import roots,archive,st,u1r,signature,component_ids
from verify_expression_holdout import decode,sha
from u1r import transition as tr
if not __debug__:raise RuntimeError('assertions required')
def main():
    folder=pathlib.Path(sys.argv[1]);D=P.parents[2]/'artifacts/U1_R_UNIFIED'
    summary=json.loads((D/'formation_integration_result.json').read_bytes())
    # Select all gains, not a favourable subset.
    targets=[w for w in summary['windows'] if w['gained']];pre_gate_words={}
    oldgroups,_,_=archive('G1');pins=json.loads((folder/'source_pins.json').read_bytes());cases=[];raw=[]
    for w in targets:
        key=tuple(w['key'])
        if w['label']=='screen':world=roots(oldgroups[key])
        else:
            entry=next(x for x in pins['raw_objects'] if x['path']==key[0]);blob=(folder/entry['sha']).read_bytes();assert sha(blob)==entry['sha']
            records=[json.loads(line) for line in gzip.decompress(blob).splitlines()]
            f=next(r for r in records if r['index']==key[2]);rows,t,_=decode(f)
            tape=tuple(decode(r)[2] for r in records if r['index']>f['index'] and r['phase']==0)
            world=u1r.World.from_base(st.World(key[1],rows,t,tape))
        while world.base.cursor<len(world.base.tape):
            before=world;after,e=real(before)
            for fill in w['gained']:
                sig=tuple(fill);t,j,epoch,k,v=fill
                if before.base.tick!=t:continue
                assert sig in signature(e)
                prod=[r for r in e['accepted'] if ((j,st.M+k),v) in r['writes']]
                assert len(prod)==1
                producer=prod[0];a,p=producer['actor'],producer['address']
                assert producer['kind']=='WRITE' and ((a,st.R0),v) in producer['reads']
                gates=[g for g in e['gate'] if g[0]==a and p<=g[1]<p+4 and g[2]!=g[3]]
                prior=before.checkpoint()
                if gates:
                    assert len(gates)==1
                    target=tuple(gates[0]);actual_gate=tr.gate_one;hits=[]
                    pre_gate_words[key[0],a,p,before.base.rows[a][st.E]]=tuple(before.base.rows[a][st.M+p:st.M+p+4])
                    def removed(rows,j,active):
                        n,ev=actual_gate(rows,j,active)
                        if ev is not None and tuple(ev)==target:
                            hits.append(target);return rows,None
                        return n,ev
                    with patch.object(tr,'gate_one',removed):_,ew=real(before)
                    assert hits==[target];kind='actual_gate_withdrawal'
                else:
                    # Restore observed pre-gate source word from the matched
                    # earlier cut, not an arbitrary new opcode.
                    old_word=pre_gate_words[key[0],a,p,before.base.rows[a][st.E]]
                    assert tuple(before.base.rows[a][st.M+p:st.M+p+4])==tuple(producer['word'])
                    rw=st.patch(before.base.rows,{(a,st.M+p+i):q for i,q in enumerate(old_word)})
                    cf=u1r.World(replace(before.base,rows=rw),before.history)
                    _,ew=real(cf);kind='earlier_word_restoration'
                cf=u1r.World(replace(before.base,rows=st.patch(before.base.rows,{(a,st.R0):(v+1)%3})),before.history)
                _,es=real(cf)
                assert sig not in signature(ew) and sig not in signature(es)
                assert before.checkpoint()==prior and real(before)==(after,e)
                cases.append({'label':w['label'],'key':key,'signature':sig,'producer':[a,p],'source_word':producer['word'],'previous_source_word':pre_gate_words[key[0],a,p,before.base.rows[a][st.E]],'source_withdrawal':kind,
                    'actual':e['firstfill'],'withdrawal':ew['firstfill'],'supply_changed':es['firstfill'],'restored':e['firstfill']})
                raw.append({'label':w['label'],'key':key,'before':json.loads(prior),'actual':e,'source_withdrawal':ew,'supply_intervention':es})
            world=after
    assert len(cases)==sum(len(w['gained']) for w in targets)==2
    if len(sys.argv)==3:pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(r)+b'\n' for r in raw),mtime=0))
    print(json.dumps({'input_commit':'a353bdef93833ccbc40f1fd9510e5ec55bbb87a8','component_ids':component_ids(),
          'checks':{'gains_verified':len(cases),'source_loss':len(cases),'supply_loss':len(cases),'restoration':len(cases)},
          'cases':cases,'boundary':'matched counterfactuals of engineering gains; not independent natural ancestry'},sort_keys=True,indent=2))
if __name__=='__main__':main()
