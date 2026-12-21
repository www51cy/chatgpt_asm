"""Finite engineering factorial: decoder retention and actual gate formation.
No natural launch, no physical source modifications or operation protection.
"""
import gzip,json,pathlib,sys,collections,itertools
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r,fillid
from u1r import transition as tr
from u1r.relations import _compose_derived,derive
from u1r.continuity import component_ids
if not __debug__:raise RuntimeError('assertions required')
def normalize(word):
    """Same decoder choice, NOT functional identity or equal value/target."""
    if len(word)!=4 or any(v not in (0,1,2) for v in word):return None
    op,arg=3*word[0]+word[1],3*word[2]+word[3]
    if op in (0,1,4,5):return op,0 # actual derive does not use arg
    if op==2:return op,arg%2
    if op==3:return op,arg%3
    if op==6:return op,arg
    return None

def classify(w,rows,r,parts,semantic,gate,revival=False):
    j,k=r.actor,r.address;h,b,x=w.history[j],w.base.rows[j],rows[j]
    word=lambda a:tuple(a[st.M+k:st.M+k+4])
    wh,wb,wx,wi=word(h),word(b),word(x),word(parts[4][j])
    same=h[st.E]==b[st.E]==x[st.E]
    literal=same and wx in (wh,wb)
    decoded=same and normalize(wx) is not None and normalize(wx) in (normalize(wh),normalize(wb))
    formed=same and wi==wb and wi!=wx and any(a==j and k<=p<k+4 and v0!=v1 for a,p,v0,v1 in parts[6])
    # Original literal rule always included, with two independently defined
    # eligibility extensions. No operation- or address-dependent exception.
    control_formed=same and parts[4][j][st.S]==3 and x[st.S]==2 and any(a==j and p>=48 and v0!=v1 for a,p,v0,v1 in parts[6])
    decision=literal or semantic and decoded or gate and formed or revival and control_formed
    return decision,{'actor':j,'address':k,'kind':r.kind,'epoch':x[st.E],
        'h':wh,'b':wb,'input':wi,'x':wx,'literal':literal,'decoded':decoded,
        'gate_formed':formed,'control_formed':control_formed,'selected':decision}

def candidate(w,semantic,gate,reverse=False,*,reserve=False,revival=False):
    captured={};observations=[]
    original=tr.prepare
    def prep(*args,**kwargs):
        parts=original(*args,**kwargs);captured['parts']=parts;return parts
    def combine(rows,rels,t):
        parts=captured['parts'];assert rows==parts[0]
        chosen=[]
        for r in rels:
            yes,d=classify(w,rows,r,parts,semantic,gate,revival)
            if not revival:d.pop('control_formed')
            observations.append(d)
            if yes:chosen.append(r)
        if not reserve:return _compose_derived(rows,chosen,t)
        # Actual expressed requests compete first, before formation permits
        # commitment. Every request already passed present H activation.
        claims=collections.defaultdict(set)
        for r in rels:
            for k,v in r.writes:claims[k].add(v)
        conflicts={k for k,values in claims.items() if len(values)>1}
        selected=[r for r in chosen if not any(k in conflicts for k,_ in r.writes)]
        result,accepted,_,status=_compose_derived(rows,selected,t)
        return result,accepted,tuple(sorted(conflicts)),status
    with patch.object(tr,'prepare',prep),patch.object(tr,'_compose_derived',combine):
        n,e=u1r.step(w,reverse)
    return n,e,sorted(observations,key=lambda d:(d['actor'],d['address']))

def signature(e):
    return {(e['tick'],*x) for x in fillid(e)}

def roots(rs):
    a=rs[0];w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
    assert w.digest()==a['before'];return w

def main():
    groups,z,r=archive('G1')
    previous={}
    priorfile=P.parents[2]/'artifacts/U1_R_UNIFIED/retained_world.jsonl.gz'
    for row in map(json.loads,gzip.open(priorfile,'rt')):
        previous.setdefault(tuple(row['key']),[]).append(row['event'])
    # Exhaustive four-trit decoder classes, independent of actual state.
    words=list(itertools.product(range(3),repeat=4))
    classes=collections.Counter(normalize(word) for word in words)
    assert sum(classes.values())==81 and classes[None]==18
    arms={'literal':(False,False),'decoded':(True,False),'gate':(False,True),'both':(True,True)}
    totals={};raw=[];windows={};loss_sources=[];stats=collections.Counter()
    for key,rs in groups.items():
        w=roots(rs);old=set()
        for ref in rs:
            n,e=u1r.step(w);assert st.enc(e)==st.enc({k:ref[k] for k in e})
            old|=signature(e);w=n;stats['base_event_exact']+=1
        oldlive=sum(x[st.S]==2 for x in w.base.rows)
        for arm,(se,ga) in arms.items():
            w=roots(rs);new=set();count=collections.Counter()
            for i,ref in enumerate(rs):
                n,e,d=candidate(w,se,ga)
                nr,er,dr=candidate(w,se,ga,True)
                assert (n,e,d)==(nr,er,dr);stats['reverse_exact']+=1
                assert u1r.World.restore(n.checkpoint())==n;stats['checkpoint_exact']+=1
                if arm=='literal':
                    assert st.enc(previous[key][i])==st.enc(e);stats['prior_literal_exact']+=1
                accepted={(x['actor'],x['address']) for x in e['accepted']}
                first={(j,st.M+k,v) for j,k,v in e['firstfill']}
                for a in d:
                    if not a['literal'] and a['selected']:
                        count['extended_selected']+=1
                        if a['decoded']:count['decoded_selected']+=1
                        if a['gate_formed']:count['gate_selected']+=1
                        k=(a['actor'],a['address'])
                        if k in accepted:
                            count['extended_committed']+=1
                            rel=next(x for x in e['accepted'] if (x['actor'],x['address'])==k)
                            if any((j,f,v) in first for (j,f),v in rel['writes']):count['extended_firstfill_producer']+=1
                if arm=='literal' and signature(ref)-signature(e):
                    for lost in sorted(signature(ref)-signature(e)):
                        t,j,epoch,k,v=lost
                        loss_sources.append({'key':key,'signature':lost,'original_producers':[
                            {'actor':x['actor'],'address':x['address'],'word':x['word'],'kind':x['kind']}
                            for x in ref['accepted'] if [[j,st.M+k],v] in x['writes']]})
                new|=signature(e)
                raw.append({'key':key,'arm':arm,'event':e,'classification':d})
                w=n
            row={'key':key,'old':len(old),'new':len(new),'lost':sorted(old-new),'gained':sorted(new-old),
                 'old_live':oldlive,'new_live':sum(x[st.S]==2 for x in w.base.rows),'extended':dict(count)}
            windows.setdefault(arm,[]).append(row)
    for arm,ws in windows.items():
        result={k:sum(x[k] for x in ws) for k in ('old','new','old_live','new_live')}
        result.update(lost=sum(len(x['lost']) for x in ws),gained=sum(len(x['gained']) for x in ws),
                      unified_old_live=sum(x['old_live'] for x in ws if x['key'][1]=='unified'),
                      unified_new_live=sum(x['new_live'] for x in ws if x['key'][1]=='unified'))
        result['status']='LIMITED_SCREEN_PASS' if not result['lost'] and result['unified_new_live']>result['unified_old_live'] else 'REJECT'
        result['extended']=dict(sum((collections.Counter(x['extended']) for x in ws),collections.Counter()))
        totals[arm]=result
    if len(sys.argv)==2:pathlib.Path(sys.argv[1]).write_bytes(gzip.compress(b''.join(st.enc(x)+b'\n' for x in raw),mtime=0))
    elif len(sys.argv)!=1:raise ValueError('usage: verify_expression_formation.py [raw.gz]')
    print(json.dumps({'input_commit':'a353bdef93833ccbc40f1fd9510e5ec55bbb87a8','component_ids':component_ids(),
        'archive_sha256':{'gzip':z,'raw':r},'checks':dict(stats),'decoder_words':81,'decoder_classes':len(classes)-1,
        'arms':totals,'windows':windows,'prior_loss_sources':loss_sources,
        'boundary':'fixed 40x8 archived engineering windows, test-only eligibility; no full physical cost proof or natural run'},sort_keys=True,indent=2))
if __name__=='__main__':main()
