"""Read-only bounded source/consumer screen of the actual §119 successor."""
import collections,gzip,json
from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent/'joint_relation_consumer/run119'
e=json.load(gzip.open(D/'events.json.gz'));s=dict(map(json.loads,gzip.open(D/'states.jsonl.gz','rt')))
uid=3;child=4;cut=7080;end=26245
assert ['ALLOC',cut,uid,child] in e['events']
tr=[x for x in e['trace'] if x['uid']==uid and cut<x['tick']<=end];reads=[x for x in tr if x['op']==1];writes=[x for x in tr if x['op']==2];child_writes=[]
for x in writes:
    if x['arg']!=0 or x['child']!=child:continue
    y=next(y for y in reversed(tr) if y['tick']<x['tick'] and y['op'] in (1,6));source=y['ptr'] if y['op']==1 or y['arg']>7 else y['arg'];before=next(n for n in s[x['tick']-1] if n[0]==child);after=next(n for n in s[x['tick']] if n[0]==child)
    assert before[3][x['ptr']] is None and after[3][x['ptr']]==x['reg']
    child_writes.append(dict(tick=x['tick'],address=x['ptr'],value=x['reg'],source_tick=y['tick'],source_op=y['op'],source_addr=source))
checks=[x for x in e['copy_checks'] if (x['writer'],x['recipient'])==(uid,child)]
assert len(checks)==1 and not checks[0]['actual_read'] and checks[0]['source']['tick']==20336 and checks[0]['source']['op']==6
assert len(reads)==288 and len(writes)==27 and len(child_writes)==2 and all(x['source_op']==6 for x in child_writes)
result=dict(uid=uid,child=child,cut=cut,end=end,read_dispatches=len(reads),program_read_dispatches=sum(x['ptr']>=48 for x in reads),distinct_program_read_addresses=len({x['ptr'] for x in reads if x['ptr']>=48}),write_dispatches=len(writes),self_write_dispatches=sum(x['arg']==1 for x in writes),child_writes=child_writes,actual_program_checks=checks,validated_program_writes=0,whole_machine_steps=0,boundary='finite historical dispatch/receipt screen; not all-future reachability or complete intra-slot source certificate')
print(json.dumps(result,sort_keys=True,separators=(',',':'),ensure_ascii=False))
