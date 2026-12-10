"""Strengthen trace witnesses with native flow events and continuous pointer rows."""
import contextlib,io,json,collections
with contextlib.redirect_stdout(io.StringIO()):
    from verify90 import A,X,w,recur,depth,captures
flow=collections.defaultdict(list)
for x in A['flow_events']:
    flow[x['uid']].append(x)
for x in w:
    e,r=x['event'],x['read'];u=e['pair'][0];t=e['tick'];a=e['result']
    assert not any(t<y['tick']<r['tick'] and y['op']==3 for y in flow[u])
    assert all(any(n[0]==u and n[7]==a for n in X[i][1]) for i in range(t,r['tick']))
print(json.dumps(dict(pointer_continuity=len(w),validated=sum(bool(x['transfers']) for x in w),recaptured=len(recur),max_recapture_chain=max(depth[k] for k in captures),first_intervening_flow=[x for x in flow[1] if 11601<x['tick']<11603]),sort_keys=True,separators=(',',':')))
