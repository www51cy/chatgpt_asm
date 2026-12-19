"""Zero-step comparison and actual material/source reconstruction for §125."""
from run125 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
from engineering.candidates.u1_content_relation_bootstrap import continuation
from engineering.candidates.u1_source_port_contract import matching_read
from asm_core._bootstrap.isa import decode_instruction


def main():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(OUT/name)==h,name
    def load(d):return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);assert list(B)==list(range(CUT+1,END+1))
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    t=next(t for t in B if B[t]!=A[t]);assert t==22819
    diff=[(n[0],k,v,w) for n,m in zip(A[t],B[t]) for k,(v,w) in enumerate(zip(n,m)) if v!=w]
    assert diff==[(3,6,2,8),(3,7,0,49)]
    # Rebuild the historical source screen without executing any historic slots.
    src=None;screen=[];same=0;writes0=0
    for y in sorted((y for y in E['trace'] if y['uid']==3),key=lambda y:y['tick']):
        i=y['tick'];n=node(A,i,3)
        if y['op'] in (1,6):src=dict(op=y['op'],pc=y['pc'],ptr=y['ptr'],tick=i,value=n[8])
        if (y['op'],y['arg'],y['child'],y['ptr'])!=(2,0,4,0):continue
        writes0+=1
        if not matching_read(src,0,y['reg']):continue
        same+=1;c=node(A,i-1,4);result=continuation(n[3],y['pc'],0,y['reg'],src,c[3])
        if result is not None and src['pc']==result[0]:screen.append([i,src['tick'],c[3][0],y['reg'],result[0],result[1]])
    assert (writes0,same,len(screen),screen[0])==(274,257,123,[22819,22815,1,2,8,49])
    x,=G['active_reentry_events'];assert x['tick']==t and x['source']['tick']==22815 and x['old']==1 and x['new']==2
    tr={(y['tick'],y['uid']):y for k in ('trace','flow_events') for y in G[k]}
    assert tr[22815,3]['op']==1 and tr[22815,3]['ptr']==0 and node(B,22815,3)[8]==2
    assert tr[22819,3]['op']==2 and tr[22819,3]['ptr']==0 and node(B,t,4)[3][0]==2
    assert tr[22820,3]['op']==1 and tr[22820,3]['ptr']==49 and node(B,22820,3)[8]==node(B,22820,3)[3][49]==1
    checks=[y for y in G['copy_checks'] if y['writer']==3 and y['recipient']==4]
    verified=[y for y in checks if y['actual_read']];assert [y['tick'] for y in verified]==[22824,22827]
    assert all(y['source']['tick']==22820 and matching_read(y['source'],49,1) for y in verified)
    assert node(B,22823,4)[3][49] is None and node(B,22824,4)[3][49]==node(B,22827,4)[3][49]==1
    assert tr[22824,3]['pc']==1 and tr[22827,3]['pc']==6 and tr[22827,3]['op']==2
    cov=G['coverage_events'];assert cov[0]==dict(kind='activate',pair=[3,4],tick=22827,address=49)
    assert cov[-1]==dict(kind='release',pair=[3,4],tick=23684)
    assert collections.Counter(y['kind'] for y in cov)=={'activate':1,'advance':82,'release':1}
    birth,=[y for y in G['events'] if y[0]=='BIRTH'];bt=birth[1];assert birth[:5]==['BIRTH',24360,3,4,4]
    full=next(i for i in B if all(v is not None for v in node(B,i,4)[3]));assert full==23684 and not node(B,full,4)[5]
    assert tr[bt,3]['op']==4 and tr[bt,3]['pc']==9 and node(B,bt,4)[5] and node(B,bt,4)[3][48:]==birth[5]
    assert all(node(B,i,4)[3][90]==node(B,i,4)[3][43]==1 for i in range(CUT+1,bt+1))
    # All actual child material changes prior to birth correspond to native child WRITEs.
    growth=[];changes=[];last=node(A,CUT,4)[3];source=None;write_sources=[]
    cp0=r.restore_exact(make,start);source=cp0.reg_source[3];assert source['tick']==13428
    prov={(y['tick'],y['ptr']):y for y in G['provenance'] if y['writer']==3 and y['recipient']==4};check={(y['tick'],y['ptr']):y for y in checks}
    for i in range(CUT+1,bt+1):
        cur=node(B,i,4)[3];d=[(a,v,w) for a,(v,w) in enumerate(zip(last,cur)) if v!=w];y=tr.get((i,3))
        if y and y['op'] in (1,6):source=dict(op=y['op'],pc=y['pc'],ptr=y['ptr'],tick=i,value=node(B,i,3)[8])
        if y and (y['op'],y['arg'],y.get('child'))==(2,0,4):
            a=y['ptr'];assert cur[a]==y['reg']==source['value'];kind='same_READ' if matching_read(source,a,y['reg']) else 'other_READ' if source['op']==1 else 'LOAD'
            if a>=48:assert check[i,a]['source']==source and check[i,a]['actual_read']==(kind=='same_READ') and prov[i,a]['new']==cur[a]
            write_sources.append(dict(tick=i,address=a,old=last[a],new=cur[a],source_tick=source['tick'],source_op=source['op'],source_pc=source['pc'],source_ptr=source['ptr'],kind=kind))
        if d:
            assert len(d)==1;addr,old,new=d[0];assert y and (y['op'],y['arg'],y['ptr'],y['reg'],y['child'])==(2,0,addr,new,4)
            row=[i,addr,old,new];changes.append(row)
            if old is None:growth.append(row)
        last=cur
    assert len(growth)==90 and len({v[1] for v in growth})==90 and growth[-1][0]==full
    assert len([z for z in growth if z[0]>=t])==82
    # Protected producer/consumer words survive through full material formation, not indefinitely.
    for pc in (1,8):
        w=node(B,CUT+1,3)[3][48+4*pc:52+4*pc]
        assert all(node(B,i,3)[3][48+4*pc:52+4*pc]==w for i in range(CUT+1,full+1))
    assert len(G['blocks'])==23 and all((z['address']-48)//4 in (1,8) for z in G['blocks'])
    cps=[]
    for name in ('start.json','first.json','end.json'):
        cp=r.read_checkpoint(OUT/name);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        if name=='end.json':
            write_table(P/'terminal125.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal125.csv')==(ids,mat)
        cps.append([name,tick])
    # Successor expression is not another completed productive relation.
    later=sorted((z for (i,u),z in tr.items() if u==4 and i>bt),key=lambda z:z['tick']);ops=collections.Counter(z['op'] for z in later)
    assert ops[0]==1 and ops[1]==2 and ops[2]==5
    refusal,=[z for z in G['refusal_events'] if z['uid']==4];assert refusal==dict(tick=24378,uid=4,pc=1,next_pc=2,occupancy=3)
    assert ['RECLAIM',25324,3] in G['events'] and not any(z['writer']==4 and z['recipient']!=4 for z in G['copy_checks'])
    assert node(B,END,4)[9]==-1
    bw=node(B,bt,4)[3][48:];assert decode_instruction(node(B,bt,4)[3],1)[0]==0
    assert all(node(B,i,4)[3][52:54]==[0,0] for i in range(bt,24379))
    assert all(node(B,i,4)[3][76:78]==[0,1] for i in range(bt,24374))
    last_prog={z['address']:z for z in write_sources if z['address']>=48};assert set(last_prog)|{90}==set(range(48,92))
    assert all(last_prog[a]['new']==bw[a-48] for a in last_prog)
    for name,rows in [('screen125.csv',screen),('growth125.csv',growth)]:
        with (P/name).open('w',newline='') as z:
            w=csv.writer(z,lineterminator='\n');w.writerow(['tick','source_tick','old','new','next_pc','next_ptr'] if name.startswith('screen') else ['tick','address','old','new']);w.writerows(rows)
    with (P/'writes125.csv').open('w',newline='') as z:
        w=csv.DictWriter(z,fieldnames=list(write_sources[0]),lineterminator='\n');w.writeheader();w.writerows(write_sources)
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_diff_fields=diff,screen_count=len(screen),source_read_writes0=same,first_reentry=x,verified=verified,coverage_advances=82,full=full,birth=birth[:5],birth_pc=9,retained43_90_to_birth=True,protected_words_through_full=True,growth_after_cut=len(growth),growth_after_reentry=82,program_growth=sum(z[1]>=48 for z in growth),content_growth=sum(z[1]<48 for z in growth),writes_by_source=dict(collections.Counter(z['kind'] for z in write_sources)),program_writes_by_source=dict(collections.Counter(z['kind'] for z in write_sources if z['address']>=48)),last_program_sources=dict(collections.Counter(z['kind'] for z in last_prog.values())),birth_program_words=[''.join(map(str,bw[j:j+4])) for j in range(0,44,4)],successor_ops=dict(ops),successor_refusal=refusal,successor_new_child=False,successor_crossnode_checks=0,terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in B[END]],checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
