"""Rebuild authenticated, sparse evidence archive, using preceding D cache and new R9 original production objects."""
import pathlib
prefix=pathlib.Path('audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
exec(prefix)
v=W/'audit_r9';dest=v/'verified_archive';q=json.loads((v/'c_uh2_mcl1_r9_functional_causal_result.json').read_bytes())
ts=set(R['validation']['event_steps'])|{1,98,99,692}|{t+k for t in q['fixture_steps'] for k in range(7)}
for t in sorted(ts):
 e=event(t);d=f'segment_{(t-1)//128+1:05}';fs,cl=segs[d];nm=f'event_{t:05}.json.gz';p=dest/d;p.mkdir(parents=True,exist_ok=True)
 (p/'CLOSE.json').write_bytes(canon(cl));(p/nm).write_bytes(obj(d,fs[d+'/'+nm]))
print('authenticated events',len(ts),'segments',len(segs))
