"""Join actual generator versions with the productive sibling's transactions; zero steps."""
import collections as co
import gzip, json, sys
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
A=Path(sys.argv[1])/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
E=json.load(gzip.open(A/'events.json.gz','rt'))
S={t:{r[0]:r for r in rr} for t,rr in map(json.loads,gzip.open(A/'states.jsonl.gz','rt'))}
trace=E['trace']+E['flow_events']; u=12
sw=[z for z in E['selfwrites_all'] if z['writer']==u and z['changed'] and z['band']=='program']
versions=[]
for z in sw:
    t=z['tick']; p=(z['ptr']-48)//4; i=48+4*p
    pre=S[t-1][u][3][i:i+4]; post=S[t][u][3][i:i+4]
    assert pre[z['ptr']-i]==z['old'] and post[z['ptr']-i]==z['new']
    changes=[x['tick'] for x in E['generic_writes'] if x['uid']==u and x['changed'] and x['tick']>t and i<=x['address']<i+4]+[x['tick'] for x in E['provenance'] if x['recipient']==u and x['changed'] and x['tick']>t and i<=x['ptr']<i+4]
    stop=min(changes,default=68488); hits=sorted(x['tick'] for x in trace if x['uid']==u and t<x['tick']<stop and x['pc']==p)
    versions.append(dict(tick=t,writer_pc=z['pc'],address=z['ptr'],old_word=pre,new_word=post,old_decode=decode_code(pre),new_decode=decode_code(post),stop=stop,fetch_ticks=hits))
assert [z['tick'] for z in versions]==[61861,61871,61886,61891,65085,65089]
assert [len(z['fetch_ticks']) for z in versions]==[6,0,0,0,1,0]
assert versions[0]['old_decode']==(4,5) and versions[0]['new_decode']==(4,8)
assert versions[4]['fetch_ticks']==[65089]
transactions=[]
for a in [z for z in E['events'] if z[0]=='ALLOC' and z[2] in (10,12,13,14) and z[1]>=32625]:
    _,t,p,c=a; b=next((z for z in E['events'] if z[0]=='BIRTH' and z[3]==c),None); end=b[1] if b else 68487
    rr=S[end][c]; coverage=sum(v is not None for v in rr[3]); writes={z['ptr'] for z in E['provenance'] if z['writer']==p and z['recipient']==c and z['changed'] and t<=z['tick']<=end}
    contracts=[z for z in E['production_role_events'] if z['pair']==[p,c] and z['kind']=='contract']; match=[z for z in E['production_role_events'] if z['pair']==[p,c] and z['kind']=='birth']
    transactions.append(dict(pair=[p,c],allocate=t,birth=b[1] if b else None,coverage=coverage,changed_program_addresses=len({v for v in writes if v>=48}),contract_cells=len(contracts[0]['cells']) if contracts else None,matching_cells=len(match[0]['matching_cells']) if match else None))
assert [z['coverage'] for z in transactions]==[92,92,92,2]
assert [z['matching_cells'] for z in transactions]==[None,10,10,None]
print(json.dumps(dict(uid12_versions=versions,transactions=transactions,machine_steps=0),sort_keys=True,indent=2))
