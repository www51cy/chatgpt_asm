"""Merge four completed zero-step audit receipts and verify relation succession.
No machine step, no change to physical candidate or original run.
"""
from run183 import *
from checkpoint import _decode
from collections import Counter

A={a:load(T/f'audit_arm_{a}.json') for a in S['arms']}
assert all(x['arm']==a and x['common_verified'] and x['prefix_entries']==85016 for a,x in A.items())
R={a:x['result'] for a,x in A.items()}
assert [R[a]['coverage13'] for a in ('11','10','01','00')]==[92,1,1,2]
assert [len(R[a]['births']) for a in ('11','10','01','00')]==[1,0,0,0]
assert [R[a]['advances13'] for a in ('11','10','01','00')]==[90,0,0,0]
# Verify the existing reference archive hashes and legal prefix input again.
assert H(gzip.decompress((T/'prefix_57344.json.gz').read_bytes()))=='2f49652d4bc7ce5f1cac512f005a851061dc55917714f44cb80b77a8fcb0a977'
for l in (P/'SHA256SUMS').read_text().splitlines():
    h,n=l.split(None,1); q=P/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((P/(n+'.gz')).read_bytes()))==h,n
assert H((T/'protocol183.json').read_bytes())=='62cb0536fc64cb0dcd008dea2d332b185f6b71b744952a9b1157372b79dbfca9'
assert H((T/'run183.py').read_bytes())=='ac2e4c1326c2ef16428e31c6fa543be5d8c6421730128e97b215c4cb38671d50'
e=load(O/'11/events.json.gz'); st=load(O/'11/start.json.gz'); en=load(O/'11/end.json.gz')
def strides(c):return _decode(dict(c['payload']['pool_state']['items'])['delivery_stride'])
assert strides(st)=={11:59,12:85} and strides(en)=={11:59,13:31}
D=e['delivery_events'];g,release=[r for r in D if r['kind']!='advance'];assert (g['tick'],g['producer'],g['uid'],g['stride'],g['relation_tick'])==(65254,12,13,31,64579)
assert release==dict(kind='release',stride=85,tick=67713,uid=12)
assert ['RECLAIM',67713,12] in e['events'] and ['ALLOC',67713,13,14] in e['events']
old=[r for r in D if r['kind']=='advance' and r['pair']==[12,13]]; new=[r for r in D if r['kind']=='advance' and r['pair']==[13,14]]
assert len(old)==481 and len(new)==90 and old[-1]['tick']==65161 and new[0]['tick']==67716
assert all(r['stride']==85 for r in old) and all(r['stride']==31 for r in new)
formation=next(r for r in old if r['tick']==g['relation_tick']);assert (formation['address'],formation['source']['ptr'],formation['source']['pc'])==(69,38,7)
assert (formation['address']-formation['source']['ptr'])%92==g['stride']
checks=[r for r in e['copy_checks'] if r['writer']==12 and r['recipient']==13 and r['ptr']==69];assert checks==[dict(actual_read=False,pc=5,ptr=69,recipient=13,source=formation['source'],tick=64579,writer=12)]
assert any(r['tick']==64579 and r['uid']==12 and r['op']==2 and r['arg']==0 and r['ptr']==69 and r['reg']==2 and r['child']==13 for r in e['trace'])
post=[r for r in e['trace'] if r['uid']==12 and r['tick']>65254 and r['op']==2 and r['arg']==0 and r['child']==13];assert len(post)==39
source12=Counter(r['source']['pc'] for r in old);source13=Counter(r['source']['pc'] for r in new)
assert source12=={7:393,9:88} and source13=={4:90}
assert Counter((r['op'],r['arg']) for r in e['trace'] if r['uid']==13 and r['pc']==9)=={(1,5):20,(1,4):3}
assert not any(r['tick']>=g['tick'] for r in old) and release['tick']<new[0]['tick']
# At birth both tokens are stored; neither a shared active consumer nor a post-birth use of 85 is witnessed.
proof=dict(start_strides=strides(st),end_strides=strides(en),grant=g,release=release,formation_advance=formation,formation_copy_check=checks[0],old_last_advance=old[-1],new_first_advance=new[0],old_advances=len(old),new_advances=len(new),old_advances_after_grant=0,co_residence_ticks=release['tick']-g['tick'],postbirth_native_parent_writes=len(post),source_pc_old=dict(source12),source_pc_new=dict(source13),child_read9_executions=23,child_read9_delivery_sources=0,scope='Finite historical succession of stride tokens; storage co-residence is not effective co-consumption. No post-grant old-token withdrawal and no proof that all old functional contributions are lost. Gate-formed PC9 READ feeds 88 deliveries, but the new token formation source is READ7. Conditional causal joint necessity from four arms; not independent pure opcode mediation.')
write(T/'succession183.json',proof)
write(T/'evidence183.json',dict(protocol=S,prefix_entries=85016,attempt_done_rows=2*S['budget'],checkpoint_restore='PASS',matrix_noninterference='PASS',keep_full_terminal_and_all_ledgers='PASS',arms=R,coverage_interaction=92,birth_interaction=1,delivery_interaction=90,succession=proof))
write(T/'matrix183.json',[x['matrix'] for x in A.values()]); rows=[r for x in A.values() for r in x['csv']]
with (T/'delivery183.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (O/'SHA256SUMS').open('w') as f:
    for q in sorted(O.rglob('*')):
        if q.is_file() and q.name!='SHA256SUMS':
            name=str(q.relative_to(O));b=q.read_bytes()
            if q.name in ('attempts.jsonl.gz','start.json.gz','end.json.gz'):
                name=name.removesuffix('.gz');b=gzip.decompress(b)
            f.write(H(b)+'  '+name+'\n')
print(enc(proof));print('raw manifest',len((O/'SHA256SUMS').read_text().splitlines()),'attempt rows',2*S['budget'])
