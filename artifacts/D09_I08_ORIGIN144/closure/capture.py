"""Instrument the pinned replay in memory. No change to the frozen source or packets."""
from pathlib import Path
import hashlib,json,sys,gzip,csv,collections,io
if not __debug__: raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
p=here.parent/'unified/regress.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='da3e2d5f59f140f12ba73d1dc7ec01839c659bc521082af3d9922a6595117c1b'
s=p.read_text()
a='            pre_sha = H(pre_b64.encode())'
assert s.count(a)==1
s=s.replace(a,'''            observe(locals())
'''+a).split('    # ---------------- write paired.csv.gz')[0]+'''
    assert rows_total==53660 and ticks_done==68488 and not mismatch_counts
main()
'''
out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
sys.argv=[str(p)]
rows=io.StringIO();wr=csv.writer(rows,lineterminator='\n')
wr.writerow('index tick uid child pc op raw group p0 stored_ptr r0 stored_reg pc_after pc_control material_diff fill lost_fill pre control_pre post control_post'.split())
C=collections.Counter()
def observe(v):
    a=v['slots_pre'][0];n=v['pre_n'];r=v['r'];u=v['u'];t=v['t'];i=v['row_index'];fx=v['fx']
    rel=r['op']==7 and (u,r['pc']) in fx['rel_map']
    ptr=a['p0']!=n['ptr'];reg=a['r0']!=n['reg']
    assert not (ptr and reg) and (not reg or rel)
    group='pointer' if ptr else 'relation' if rel else 'native'
    C[group]+=1
    fill=v['meta']['fill']
    if fill:C['fills']+=1
    packet=v['pre_b64'];post=v['out']['post']
    data.write(json.dumps([i,t,u,packet,post,v['out']['cost'],v['out']['result']],separators=(',',':'))+'\n')
    if group=='native':return
    z=[dict(q) for q in v['slots_pre']]
    z[0].update(p0=n['ptr'],r0=n['reg'])
    alt=v['pack_state'](z,v['glob_pre'])[0]
    assert (packet!=alt)==(ptr or reg)
    test=v['node_step'](alt,(t,v['typ'],u))
    b=v['post_slots'];c=v['unpack_state_b64'](test['post'])[0]
    md=sum(x!=y for h,k in zip(b,c) for x,y in zip(h['payload'],k['payload']))
    lost=0
    if fill:
        _,_,target,addr,val=fill;j=fx['slot_of'][target]
        assert b[j]['payload'][addr]==val and z[j]['payload'][addr]==3
        lost=int(c[j]['payload'][addr]!=val)
        C[group+'_fill']+=1;C['lost']+=lost
    C[group+'_changed_input']+=int(ptr or reg)
    C[group+'_changed_pc']+=int(b[0]['pc']!=c[0]['pc'])
    C[group+'_changed_material']+=int(md>0)
    wr.writerow([i,t,u,r.get('child',-1),r['pc'],r['op'],fx['raw_word'],group,a['p0'],n['ptr'],a['r0'],n['reg'],b[0]['pc'],c[0]['pc'],md,int(bool(fill)),lost,*[hashlib.sha256(q.encode()).hexdigest() for q in (packet,alt,post,test['post'])]])
with open(out/'packets','w') as data:
    exec(compile(s,str(p),'exec'),{'__file__':str(p),'observe':observe})
assert C['pointer']==1032 and C['relation']==100 and C['fills']==1290
(out/'contrast.csv.gz').write_bytes(gzip.compress(rows.getvalue().encode(),mtime=0))
(out/'contrast.json').write_text(json.dumps(C,indent=2,sort_keys=True)+'\n')
print(C)
