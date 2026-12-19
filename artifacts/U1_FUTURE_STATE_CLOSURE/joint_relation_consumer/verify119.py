"""Zero-step verification of §119 relation consumption and successor expression."""
from run119 import *
p,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
for l in (OUT/'SHA256SUMS').read_text().splitlines():
    h,f=l.split(maxsplit=1);assert H(OUT/f)==h,f
s=dict(map(json.loads,gzip.open(OUT/'states.jsonl.gz','rt')));z=dict(map(json.loads,gzip.open(FACT/'states.jsonl.gz','rt')));e=json.load(gzip.open(OUT/'events.json.gz'));g=json.load(gzip.open(FACT/'events.json.gz'))
assert list(s)==list(range(CUT+1,END+1));assert all(len(v)<=3 for v in s.values())
with (OUT/'attempts.jsonl').open() as f:
    for i,t in enumerate(s,1):assert json.loads(next(f))==['attempt',t,i] and json.loads(next(f))==['done',t,i]
    assert json.loads(next(f))==['end',len(s),len(s),'BUDGET_COMPLETE'] and not f.read()
for file,t in [('end.json',END),('boundary6093.json',6093),('first_changed_branch.json',5413)]:
    cp=r.read_checkpoint(OUT/file);q=r.restore_exact(make,cp);assert r.ns(q)==s[t]
    m,_=r.capture_node_tables(q,run_id=cp['payload']['run_id'],tick=t);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=cp['payload']['run_id'])==cp and [list(x) for x in mat]==[n[3] for n in s[t]]
node=lambda s,t,u:next((n for n in s[t] if n[0]==u),None)
tr={(x['tick'],x['uid']):x for x in e['trace']};flow={(x['tick'],x['uid']):x for x in e['flow_events']};branches={(t,u):(h,a) for t,u,h,a in e['branches']};oldflow={(x['tick'],x['uid']):x for x in g['flow_events']};checks=e['copy_checks'];prov={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in e['provenance']}
relations=[]
for b in e['relation_branch_events']:
    t,u,c,a=b['tick'],b['uid'],b['child'],b['ptr'];n=node(s,t-1,u);k=node(s,t-1,c)
    assert k[1]==u and not k[5] and n[9]==c and k[3][a]==b['value'] and n[8]==b['reg'] and n[7]==a
    assert b['native_hit']==(b['reg']==0) and b['relation_hit']==(b['reg']==b['value'])
    assert branches[t,u]==(b['relation_hit'],b['arg']) and flow[t,u]['next_pc']==b['next_pc']==node(s,t,u)[6] and node(s,t,u)[8]==b['reg']
    src=max((x for x in e['trace'] if x['uid']==u and x['tick']<t and x['op'] in (1,6)),key=lambda x:x['tick']);assert src['op']==1 and src['ptr']==a and node(s,src['tick'],u)[8]==b['reg']
    assert any(x['tick']<t and x['writer']==u and x['recipient']==c and x['actual_read'] for x in checks)
    relations.append(dict(**b,source_tick=src['tick'],source_op=src['op'],changed=b['native_hit']!=b['relation_hit']))
assert len(relations)==75 and sum(x['changed'] for x in relations)==34
first=next(x for x in relations if x['changed']);assert first['tick']==5413 and first['source_tick']==5408 and first['reg']==0 and first['value']==2 and oldflow[5413,2]['next_pc']==1
assert all(s[t]==z[t] for t in range(CUT+1,5413))
expect=json.loads(enc(z[5413]));node({5413:expect},5413,2)[6]=10;assert s[5413]==expect
assert tr[5415,2]['op']==6 and tr[5415,2]['arg']==5 and flow[5414,2]['next_ptr']==65
first_child=next(x for x in checks if x['tick']==5406 and x['writer']==2 and x['recipient']==3 and x['ptr']==64);assert first_child['source']['op']==6 and first_child['source']['tick']==5404 and first_child['source']['value']==2
# Actual birth and opcode lineage, not mere address equality.
births=[x for x in e['events'] if x[0]=='BIRTH'];assert [x[:5] for x in births]==[['BIRTH',6172,2,3,3]];assert tr[6172,2]['op']==4 and tr[6172,2]['pc']==6
assert all(node(s,t,2)[3][72:74]==[1,1] for t in range(CUT+1,6173))
assert not any(x['uid']==2 and x['address'] in (72,73) and x['changed'] and x['tick']<=6172 for x in e['generic_writes'])
assert not any(x['recipient']==2 and x['ptr'] in (72,73) and x['changed'] and x['tick']<=6172 for x in e['provenance'])
assert next(t for t in s if node(s,t,3) and all(v is not None for v in node(s,t,3)[3]))==6169
birth=node(s,6172,3);assert birth[3][48:]==births[0][5]
# Align all successor program writes with actual source dispatch and written value.
source_rows=[];last={}
for x in checks:
    if (x['writer'],x['recipient'])!=(2,3) or x['tick']>6172:continue
    y=prov[x['tick'],2,3,x['ptr']];src=x['source'];a=tr[src['tick'],2];assert a['op']==src['op'] and src['value']==y['new'];sa=a['ptr'] if a['op']==1 or a['arg']>7 else a['arg'];assert a['op'] in (1,6) and node(s,src['tick'],2)[3][sa]==y['new']
    kind='same_READ' if x['actual_read'] else 'other_READ' if a['op']==1 else 'LOAD';row=dict(tick=x['tick'],ptr=x['ptr'],value=y['new'],source_tick=src['tick'],source_addr=sa,source_kind=kind);source_rows.append(row);last[x['ptr']]=row
assert len(source_rows)==139 and set(last)==set(range(48,92)) and all(last[i]['value']==birth[3][i] for i in last)
# Actual successor allocation from opcode present at birth, and genuine subsequent WRITE.
assert ['ALLOC',7080,3,4] in e['events'] and tr[7080,3]['op']==0 and tr[7080,3]['pc']==2
assert all(node(s,t,3)[3][56:58]==[0,0] for t in range(6172,7081))
assert not any(x['uid']==3 and x['address'] in (56,57) and x['changed'] and x['tick']<=7080 for x in e['generic_writes'])
assert not any(x['recipient']==3 and x['ptr'] in (56,57) and x['changed'] and 6172<x['tick']<=7080 for x in e['provenance'])
assert last[56]['source_tick']==5695 and last[57]['source_tick']==6024
assert prov[21454,3,4,66]['new']==0 and tr[21454,3]['op']==2
assert node(s,END,4)[3][66]==0 and not node(s,END,4)[5]
for file,rows in [('branch119.csv',relations),('successor119.csv',source_rows)]:
    with (P/file).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Matrix from the actual row ledger; checkpoint endpoint matrix noninterference above.
with (P/'matrix119.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','uid','parent','live','pc','ptr','reg','content_filled','program_filled','word6','word2'])
    for arm,states,times in [('candidate',s,[5413,6172,7080,END]),('control',z,[5413,6093])]:
        for t in times:
            for n in states[t]:w.writerow([arm,t,n[0],n[1],n[5],n[6],n[7],n[8],sum(v is not None for v in n[3][:48]),sum(v is not None for v in n[3][48:]),enc(n[3][72:76]),enc(n[3][56:60])])
res=dict(steps=len(s),offline_steps=0,attempt_rows=2*len(s)+1,first_diff=5413,equal_prefix_rows=2061,relation_events=len(relations),changed=sum(x['changed'] for x in relations),all_relation_sources_READ=True,first_relation_change=first,first_child_source=first_child,first_next_LOAD=5415,birth=births[0][:5],full=6169,birth_pc=6,continuous_parent_opcode=True,prebirth_pc6_seals=sum(x['uid']==2 and x['pc']==6 and x['op']==4 and x['tick']<=6172 for x in e['trace']),successor_program_difference=sum(a!=b for a,b in zip(birth[3][48:],node(z,6093,3)[3][48:])),source_counts=dict(collections.Counter(x['source_kind'] for x in source_rows)),last_source_counts=dict(collections.Counter(x['source_kind'] for x in last.values())),successor_pc6=birth[3][72:76],successor_alloc=7080,successor_alloc_pc=2,successor_alloc_opcode_continuous=True,successor_alloc_sources=[last[56],last[57]],successor_program_write=21454,successor_actual_crossnode_checks=sum(x['writer']==3 and x['recipient']!=3 and x['actual_read'] for x in checks),total_actual_crossnode_checks=sum(x['writer']!=x['recipient'] and x['actual_read'] for x in checks),successor_seals=sum(x['uid']==3 and x['op']==4 for x in e['trace']),terminal=[[n[0],n[1],n[5],sum(x is not None for x in n[3][:48]),sum(x is not None for x in n[3][48:])] for n in s[END]],pending_carries=len(e['rule_carries']),coverage=sum(x['kind']=='advance' for x in e['coverage_events']),address_consumes=sum(x['kind']=='consume' for x in e['address_events']),joint_events=dict(collections.Counter(x['kind'] for x in e['joint_events'])),matrix_rows=18)
print(enc(res))
