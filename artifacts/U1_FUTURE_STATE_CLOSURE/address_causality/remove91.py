"""Separate corrective arm: no repeated prefix or factual run."""
from run91 import *
C=json.loads((P/'correction91.json').read_text()); F=P/'run91'; O=P/'remove91'
assert sha(D/'cp_4096.json') in (D/'SHA256SUMS').read_text()
for f,h in S['source_sha256'].items():assert sha(ROOT/f)==h,f
spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
pre=read_checkpoint(F/'pre.json');p=restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),pre)
assert capture_checkpoint(p,run_id='91-common')==pre
key=tuple(C['pair']);assert p.address_token.pop(key)==tuple(C['token']); O.mkdir(exist_ok=False)
write_checkpoint(O/'start.json',capture_checkpoint(p,run_id='91-remove-start'));off={k:len(v) for k,v in logs(p).items()};issued=done=0
with (O/'attempts.jsonl').open('x') as f,gzip.open(O/'states.jsonl.gz','wt') as z:
 for t in range(C['cut']+1,C['end']+1):
  assert issued<C['max_steps'] and any(n.live for n in p.nodes.values());issued+=1;f.write(enc(['attempt','remove',t,issued])+'\n');f.flush();p.step(t);done+=1;f.write(enc(['done','remove',t,done])+'\n');z.write(enc([t,ns(p)])+'\n')
 assert issued==done==C['max_steps'];f.write(enc(['end',issued,done])+'\n')
ev={k:v[off[k]:] for k,v in logs(p).items()}
with gzip.open(O/'events.json.gz','wt') as z:z.write(enc(ev))
write_checkpoint(O/'end.json',capture_checkpoint(p,run_id='91-remove-end'))
(O/'result.json').write_text(enc(dict(issued=issued,done=done,pre_sha=sha(F/'pre.json'),protocol_sha=sha(P/'correction91.json'),runner_sha=sha(Path(__file__)),terminal=ns(p),births=[x for x in ev['events'] if x[0]=='BIRTH'])))
