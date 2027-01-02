"""Zero-transition analysis of exact G14 production and seed of natural successor turnover."""
import gzip,json,hashlib,sys,collections as C
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;F=H/'last_producer_turnover_06';A=H/'pending_factorial_08'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def read(folder,start,end):
    r=load(folder/'result.json');out=[];last=None
    for seg in r['segments']:
        if seg['first_tick']+seg['count']<start or seg['first_tick']>=end:continue
        f=folder/seg['file'];assert v.sha_file(f)==seg['gzip_sha256']
        h=hashlib.sha256();n=0
        for line in gzip.open(f,'rb'):
            h.update(line);n+=1;z=json.loads(line)
            if start<=z['tick']<end:
                if last:assert z['before_sha']==last
                assert z['tick']==start+len(out);out.append(z);last=z['after_sha']
        assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
    assert len(out)==end-start
    return out
def main(source):
    comp=load(A/'comparison.json');assert comp['status']=='FULL_FOUR_ARM_PENDING_FACTORIAL_RECONSTRUCTED' and comp['verified_ticks']==5028
    seed=load(H/'exit_causal_07/next_pending_factorial_seed.json');c=seed['arms']['factual']['checkpoint']['payload']['config']
    arms={a:read(F if a=='factual' else A/a,243453,244710) for a in comp['arms']}
    checks={}
    for name,rows in arms.items():
        birth=comp['traces'][name]['birth'];assert birth
        first=rows[0];assert first['after_sha']==v.checkpoint_sha(c,first['after'])
        before_birth=[z for z in rows[1:] if z['tick']+1<=birth['tick']]
        covers=[z['tick']+1 for z in before_birth if (0,7,24) in effective(c,z) or any(j==0 and f//5==24 and a!=b for j,f,a,b in z['event']['input_changes']+z['event']['gate_changes'])]
        assert not covers and v.fs(c,first['after']['bodies'][0])[24]==birth['material'][24]
        checks[name]=dict(birth_field24=birth['material'][24],effective_first_write=comp['traces'][name]['first']['effective'],intervening_effective_overwrites=covers)
    f=arms['factual'][243556-243453-1];a=arms['root17_derived_only'][243556-243453-1]
    diffs=[dict(handle=[j,b['epoch']],field=i,factual=x,alternative=y) for j,(b,d) in enumerate(zip(f['after']['bodies'],a['after']['bodies'])) for i,(x,y) in enumerate(zip(v.fs(c,b),v.fs(c,d))) if x!=y]
    assert [(q['handle'],q['field']) for q in diffs]==[([0,7],24),([1,7],7),([1,7],11)]
    assert [{k:v for k,v in b.items() if k!='trits'} for b in f['after']['bodies']]==[{k:v for k,v in b.items() if k!='trits'} for b in a['after']['bodies']]
    evidence=dict(status='EXACT_FIRST_OUTPUT_PRESERVED_THROUGH_BIRTH',checks=checks,factual_vs_root17_same_birth_tick=243556,factual_vs_root17_complete_state_field_differences=diffs,child_only_difference=24,other_state_equal=False,native_calls=0)
    (A/'birth_convergence_audit.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
    # Use actual *natural* postbirth history, not the intervened terminal states.
    r=load(F/'result.json');audit=load(F/'audit_result.json');assert audit['verified_ticks']==r['committed']==33474
    raw=(F/'end.json').read_bytes();cfg,s=k.restore(raw.decode());assert s.tick==s.cursor==247130 and sha(raw)==r['terminal_sha256'] and k.checkpoint(cfg,s).encode()==raw
    assert sha(raw)=='5741d9dab1425b319783e0497ebcb7b103357ccc57e14e14c9e5f0bfa324c2e3'
    rows=read(F,243556,247130)
    assert rows[0]['before_sha']==f['after_sha'] and rows[-1]['after_sha']==sha(raw)
    products={};counts=C.Counter()
    for z in rows:
        e=z['event'];pre=e['pre_rel'];t=z['tick']+1
        for j,i,x,y in e['input_changes']+e['gate_changes']:
            if x!=y:products.pop((j,pre[j]['epoch'],i//5),None)
        for j,ep in e['releases']:
            for d in list(products):
                if d[:2]==(j,ep):products.pop(d)
        for dst,w in effective(c,z).items():
            products.pop(dst,None)
            if any(tuple(q['identity'])==(0,7) for q in w['accepted']):
                counts['g14_effective_target_writes']+=1
                if all(tuple(q['identity'])==(0,7) for q in w['accepted']):
                    products[dst]=dict(tick=t,**w);counts['g14_sole_effective_targets']+=1
    end=s.tick;release=[dict(handle=[j,b.epoch],if_resident_release_tick=b.born+cfg.ttl+1,status=b.status) for j,b in enumerate(s.bodies)]
    assert [q['if_resident_release_tick'] for q in release]==[283556,249384,249964]
    cap=249964+4096;budget=cap-end;offset=end-205464
    c2,_,tape,_=p.prepare(source);assert c2==cfg
    seg=tape[offset:offset+budget];assert len(seg)==budget and budget==6930
    for d,w in products.items():
        b=rows[-1]['after']['bodies'][d[0]];assert b['epoch']==d[1] and v.fs(c,b)[d[2]]==w['value']
    out=dict(status='ZERO_TRANSITION_G14_SUCCESSOR_TURNOVER_PREPARED_NOT_AUTHORIZED',start=end,end_cap=cap,budget=budget,
        checkpoint_path='../last_producer_turnover_06/end.json',checkpoint_sha256=sha(raw),candidate_sha256=p.CANDIDATE,
        original_tape_sha256=p.TAPE,tape_start_offset=offset,tape_end_exclusive=offset+budget,tape_slice_utf8_sha256=sha(''.join(map(chr,seg)).encode()),
        expected_releases=release,post_second_release_opportunity=4096,native_calls=0,authorized=False,arms='natural only; leave all counterfactual arms unchanged',
        exact_g14_postbirth_products_alive_at_cut=list(products.values()),postbirth_production_counts=counts,
        scientific_test='G14 is the exact natural born actor whose convergent material was actually consumed. Its two older collaborators will reach resource deadlines; test G14 role in next authentic offspring creation, actual exact product transfer and later consumption after both older identities leave. Track new productive organization, not merely retained values; if no birth or no product transfer, record bounded negative. Keep original natural trajectory and law; no reset, no replay, no step expansion.')
    (A/'next_g14_turnover_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('birth convergence',evidence,'counts',counts,'remaining exact G14 products',len(products),'next',budget,'release',release,'slice',out['tape_slice_utf8_sha256'])
if __name__=='__main__':main(sys.argv[1])
