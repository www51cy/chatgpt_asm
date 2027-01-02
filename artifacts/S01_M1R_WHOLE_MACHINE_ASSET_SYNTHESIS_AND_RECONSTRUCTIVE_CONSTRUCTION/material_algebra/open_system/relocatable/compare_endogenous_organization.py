"""Compare actual newly formed return-path organizations in both matched suffixes, excluding all pre-cut root versions. No candidate advance."""
import collections as C,gzip,json,hashlib
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;F=HERE/'natural_continue_03';A=HERE/'causal_g12_04';START=202740
def load(p):return json.loads(p.read_text())
seed=load(F/'next_causal_seed.json');comparison=load(A/'comparison.json');c=seed['factual_checkpoint']['payload']['config']
life={tuple(x['handle']):x for x in load(F/'audit_result.json')['all_individuals']}
def shape(loop,child,strict=False):
    a=tuple(loop['root']['actor']);b=tuple(loop['middle']['actor']);roles={a:'A',b:'B',child:'C'}
    out=[]
    for z in ('root','middle','last'):
        q=loop[z];target=tuple(q['target'])
        x=[q['mode'],sorted({p['raw'][0]-235 if p['raw'][0]>=235 else p['raw'][0]%6 for p in q['accepted']}),roles.get(target[:2],'other')]
        if strict:x.append(target[2])
        out.append(x)
    return v.canon(out)
class PendingObserver(o.Observer):
    def __init__(self):
        super().__init__();self.pending=[]
    def example(self,cycle,kind,record):
        super().example(cycle,kind,record)
        if kind=='return_path' and record['pending']:self.pending.append(record)
def run(folder,s0):
    s=s0;obs=PendingObserver();versions={};last_field19=None;birth=None;n=0;pending_writes=C.defaultdict(list)
    for j,b in enumerate(s['bodies']):
        for f,x in enumerate(v.fs(c,b)):
            if x is not None:
                versions[o.key(j,b,f)]=dict(tick=START-1,phase='cut',before=None,value=x,id=[START-1,'cut',j,b['epoch'],f],producers=[])
    def upd(j,b,f,a,n,t,phase,ps=()):
        if a==n:return
        versions[o.key(j,b,f)]=dict(tick=t,phase=phase,before=a,value=n,id=[t,phase,j,b['epoch'],f],producers=list(ps))
    r=load(folder/'result.json')
    for seg in r['segments']:
        if seg['first_tick']+seg['count']<=START:continue
        fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];dh=hashlib.sha256();count=0
        for line in gzip.open(fp,'rb'):
            dh.update(line);count+=1;z=json.loads(line)
            if z['tick']<START:continue
            t=z['tick'];assert s['tick']==t and z['before_sha']==v.checkpoint_sha(c,s)
            e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
            i0=[v.fs(c,b) for b in s['bodies']];i1=[v.fs(c,b) for b in pre];i2=[v.fs(c,b) for b in post]
            ch=C.defaultdict(list);gates=C.defaultdict(set)
            for j,f,a,b in e['input_changes']:ch[j].append((f,a,b))
            for j,f,a,b in e['gate_changes']:
                if a!=b:gates[j].add(f//5)
            for j,b in enumerate(pre):
                if b['status'] not in (2,3):continue
                buf=s['bodies'][j]['trits'].copy();fs=set()
                for f,a,n0 in ch[j]:
                    assert buf[f]==a;buf[f]=n0
                    if a!=n0:fs.add(f//5)
                for f in fs|gates[j]:
                    val=v.val(buf[f*5:f*5+5]);upd(j,b,f,i0[j][f],val,t,'input')
                    if f in gates[j]:upd(j,b,f,val,i1[j][f],t,'gate')
                    else:assert val==i1[j][f]
            groups=C.defaultdict(list);updates=[]
            for q in e['accepted']:
                if q['kind']=='WRITE':groups[('WRITE',q['target'])].append(q)
            for (_,addr),qs in groups.items():
                j,f=divmod(addr,40);p=i1[j][f];zv=i2[j][f];assert all(q['value']==zv for q in qs)
                if p==zv:continue
                ps=[dict(actor=o.hid(q['actor'],pre[q['actor']]),window=q['window'],raw=q['raw'],reads=q['reads']) for q in qs]
                updates.append((j,pre[j],f,p,zv,t,'write',ps))
                if pre[j]['status']==1:pending_writes[(j,pre[j]['epoch'],f)].append(dict(tick=t+1,before=p,value=zv,accepted=ps))
                if (j,pre[j]['epoch'],f)==(0,6,19) and pre[j]['status']==1:last_field19=dict(tick=t+1,before=p,after=zv,accepted=ps)
            obs.observe(t,pre,post,groups,versions,life,updates)
            for x in updates:upd(*x)
            for j,b in enumerate(post):
                if b['status']==2 and pre[j]['status']==1:
                    obs.seal(t,j,b,versions,life)
                    if (j,b['epoch'])==(0,6):birth=dict(tick=t+1,field19=i2[j][19],last_field19=last_field19)
            s=z['after'];assert z['after_sha']==v.checkpoint_sha(c,s);n+=1
        assert count==seg['count'] and dh.hexdigest()==seg['logical_sha256']
    assert n==2724 and v.checkpoint_sha(c,s)==r['terminal_sha256']
    x=obs.result();x['birth_field19']=birth
    disposition=[]
    for loop in obs.pending:
        target=tuple(loop['last']['target']);writes=pending_writes[target]
        earlier=next(w for w in writes if w['tick']==loop['last']['tick'])
        assert earlier['value']==loop['last']['actual']
        later=[w for w in writes if w['tick']>earlier['tick']]
        disposition.append(dict(target=target,loop=loop,first_overwrite=later[0] if later else None,last_effective_pending_write=writes[-1]))
    x['pending_return_path_disposition']=disposition
    assert sum(d['first_overwrite'] is None for d in disposition)==sum(len(f['loops']) for b in x['births'] for f in b['final_fields'])
    return x
f=run(F,seed['factual_checkpoint']['payload']['state']);a=run(A,seed['alternative_checkpoint']['payload']['state'])
def get_shapes(z,strict=False):
    return {shape(loop,tuple(b['handle']),strict) for b in z['births'] for f in b['final_fields'] for loop in f['loops']}
out=dict(status='MATCHED_NATIVE_POSTCUT_ORGANIZATION_RECONSTRUCTED',factual=f,alternative=a,
         common_birth_return_forms=sorted(get_shapes(f)&get_shapes(a)),same_field_forms=sorted(get_shapes(f,True)&get_shapes(a,True)),native_calls=0,
         boundary='Both arms initialize all cut material as opaque cut values, including externally edited field, never count cut value as native root; only actual postcut effective writes can root paths. Conditional A-B-A paths and own consumption, not additional trajectory interventions or proof of identical functions.')
(A/'organization_comparison.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(factual=f['cycles'],alternative=a['cycles'],factual_field19=f['birth_field19'],alternative_field19=a['birth_field19'],common=out['common_birth_return_forms'],strict=out['same_field_forms']),sort_keys=True))
for name,x in [('fact',f),('alt',a)]:
    print(name,[(b['handle'],b['tick'],[f['field'] for f in b['final_fields']]) for b in x['births']])
