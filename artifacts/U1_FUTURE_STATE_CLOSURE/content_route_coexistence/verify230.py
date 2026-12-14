"""Zero-step verification of §230 sealed prefix and interrupted raw suffix."""
import collections, zlib
from run230 import *
from checkpoint import _decode

def norm(x):return json.loads(json.dumps(x))
def main():
    p=preflight();del p
    proto=json.loads((T/'PREREG230.json').read_text());assert H((T/'run230.py').read_bytes())==proto['runner_sha256']
    start=load(O/'start.json.gz');assert start['sha256']==proto['start_sha256'];exact230(start,ContentRouteCoexistencePool)
    frames=diff=peak=0;first=None;last=None;prior_state=None;segments=[]
    with gzip.open(A/'states.jsonl.gz','rt') as ref,gzip.open(T/'run229/states.jsonl.gz','rt') as prev:
        for d in sorted(O.glob('seg*')):
            if not (d/'COMMITTED.json').exists():break
            m=json.loads((d/'COMMITTED.json').read_text());lo,hi=m['lo'],m['hi'];assert lo==frames
            cp=load(O/f'checkpoint{hi}.json.gz');assert cp['sha256']==m['checkpoint'];pool=exact230(cp,ContentRouteCoexistencePool);assert pool._next_tick==hi
            with gzip.open(d/'attempts.jsonl.gz','rt') as f:assert [json.loads(x) for x in f]==[a for t in range(lo,hi) for a in [['attempt',t],['done',t]]]
            with gzip.open(d/'states.jsonl.gz','rt') as f:
                for line in f:
                    t,ns=json.loads(line);tt,old=json.loads(next(ref));assert t==tt==frames;frames+=1;peak=max(peak,len(ns));last=ns
                    if t<8192:assert [t,ns]==json.loads(next(prev))
                    if ns!=old:
                        diff+=1
                        if first is None:first=t
            assert frames==hi and last==norm(rows(pool));s=_decode(cp['payload']['pool_state']);assert len(s['content_route_events'])>=0
            if prior_state:
                for k,v in prior_state.items():
                    if isinstance(v,list):assert s[k][:len(v)]==v,k
            prior_state=s;segments.append(dict(lo=lo,hi=hi,sha256=cp['sha256'],births=sum(x[0]=='BIRTH' for x in s['events']),routes=len(s['content_route_events']),pair_only=s['pair_only']))
    assert frames==49152 and peak<=3 and len(segments)==6
    E=norm({k:v for k,v in s.items() if isinstance(v,list)});B=load(A/'events.json.gz')
    def birth(e):return [x for x in e['events'] if x[0]=='BIRTH' and x[1]<frames]
    ob,nb=birth(B),birth(E);matches=sum(x in ob for x in nb);assert matches==2
    routes=E['content_route_events'];links=[]
    for r in routes:
        t=r['tick'];u,c=r['pair'];token=r['token'];i=token[1];assert token[0]+1==t
        capture,=[x for x in E['joint_events'] if x['kind']=='capture' and x['token']==token and x['pair']==r['pair']]
        expire,=[x for x in E['joint_events'] if x['kind']=='expire' and x['token']==token and x['pair']==r['pair']];assert expire['tick']==t and expire['reason']=='not_two_nonzero_routes'
        rec,=[x for x in E['copy_checks'] if x['tick']==token[0] and x['writer']==u and x['recipient']==c and x['ptr']==capture['ptr'] and x['actual_read'] and x['source']['tick']==capture['read_tick']]
        delta=r['terms'][r['new_route']];assert delta!=0 and r['addresses']==[14*i+6,42+i] and r['after']==[(x+delta)%3 for x in r['before']]
        links.append(dict(route_tick=t,pair=r['pair'],capture_tick=token[0],source_read=rec['source'],addresses=r['addresses'],before=r['before'],after=r['after']))
    def metrics(e):
        return dict(births=len(birth(e)),max_generation=max(x[4] for x in birth(e)),delivery_advances=sum(x['kind']=='advance' and x['tick']<frames for x in e['delivery_events']),program_selfwrite_changes=sum(x['changed'] and x['ptr']>=48 and x['tick']<frames for x in e['selfwrites_all']),allocations=sum(x[0]=='ALLOC' and x[1]<frames for x in e['events']),relation_branches=sum(x['tick']<frames for x in e['relation_branch_events']),protection_selection=[x for x in e['protection_selection_events'] if x['tick']<frames])
    # Native bootstrap READ/WRITE, independent of any assumption of continuous content identity.
    b,=[x for x in E['content_bootstrap_events'] if x['tick']==4457];src=b['source'];assert src['tick']==4455 and src['ptr']==42 and src['value']==2
    for t,op,ptr,pc in [(4455,1,42,4),(4457,2,42,8)]:assert sum(x['tick']==t and x['uid']==2 and x['op']==op and x['ptr']==ptr and x['pc']==pc for x in E['trace'])==1
    assert E['protection_selection_events'][0]['bootstrap']==b
    incomplete={}
    for q in sorted((O/'seg49152_57344').glob('*.gz')):
        d=zlib.decompressobj(31);raw=d.decompress(q.read_bytes());assert not d.eof
        lines=raw.split(b'\n')[:-1];data=[json.loads(l) for l in lines]
        incomplete[q.name]=dict(complete_json_lines=len(data),last_record=data[-1][:2] if q.name.startswith('attempts') else data[-1][0],compressed_sha256=H(q.read_bytes()),gzip_complete=False)
    result=dict(status='INTERRUPTED_PLATFORM_TIMEOUT',authorized=68488,sealed_steps=frames,sealed_attempt_done=2*frames,matched_ticks=frames-diff,different_ticks=diff,first_difference=first,peak=peak,segments=segments,prefix229_equal=8192,control=metrics(B),candidate=metrics(E),exact_birth_matches=matches,control_births=[x[:5] for x in ob],candidate_births=[x[:5] for x in nb],uid3_program_difference=sum(x!=y for x,y in zip(ob[2][5],nb[2][5])),route_count=len(routes),route_pairs=sorted({tuple(x['pair']) for x in routes}),route_first=routes[0]['tick'],route_last=routes[-1]['tick'],route_links=links,bootstrap=b,incomplete=incomplete,admitted=False)
    (T/'verified230.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('route_links','segments')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
