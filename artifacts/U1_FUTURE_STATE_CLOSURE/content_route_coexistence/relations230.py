"""Verify native flow consumption of inherited relationship predicates, zero steps."""
from collections import Counter, defaultdict
from run230 import *
from checkpoint import _decode

def main():
    p=load(O/'checkpoint49152.json.gz');s=_decode(verify_checkpoint(p)['pool_state']);a=s['relation_branch_events']
    f=Counter((x['tick'],x['uid'],x['op'],x['pc'],x['ptr'],x['next_pc']) for x in s['flow_events']);groups=defaultdict(list)
    for x in a:
        assert f[x['tick'],x['uid'],7,x['pc'],x['ptr'],x['next_pc']]==1
        assert x['native_hit']==(x['reg']==0) and x['relation_hit']==(x['reg']==x['value'])
        assert x['next_pc']==(x['pc']+1+(x['arg'] if x['relation_hit'] else 0))%11
        groups[x['uid'],x['child']].append(x)
    def changes(x):return x['next_pc']!=(x['pc']+1+(x['arg'] if x['native_hit'] else 0))%11
    rows=[dict(uid=u,child=c,first=min(x['tick'] for x in rs),last=max(x['tick'] for x in rs),branches=len(rs),native_landing_difference=sum(changes(x) for x in rs),distinct_pc_ptr_arg=len({(x['pc'],x['ptr'],x['arg']) for x in rs}),delivery_advances=sum(x['kind']=='advance' and tuple(x['pair'])==(u,c) for x in s['delivery_events'])) for (u,c),rs in sorted(groups.items())]
    result=dict(verified_flow=len(a),native_landing_difference=sum(changes(x) for x in a),by_pair=rows,scope='local comparison with native zero predicate, not a trajectory ablation')
    assert len(a)==2133 and result['native_landing_difference']==1768
    (T/'relations230.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    with (T/'relations230.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
