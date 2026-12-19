"""Read-only program-version reconstruction for the archived §200 natural path.
No machine stepping. Gate writes precede native trace, native writes follow their
matched trace slot. Only unambiguous original program READ/LOAD receipts transfer
last-change labels. The labels are observational, not counterfactual causes.
"""
import collections as C, csv, gzip, hashlib, json, sys
from pathlib import Path
D=Path(sys.argv[1]); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
H=lambda x:hashlib.sha256(x).hexdigest()
manifest=dict((n,h) for h,n in (l.split() for l in (D/'SHA256SUMS').read_text().splitlines()))
def raw(n):
 b=(D/n).read_bytes() if (D/n).exists() else gzip.decompress((D/(n+'.gz')).read_bytes()); assert H(b)==manifest[n]; return b
E=json.loads(raw('events.json')); start=json.loads(raw('start.json')); assert H(json.dumps(start['payload'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())==start['sha256']
# Full states streamed independently. Verify logical SHA first.
with gzip.open(D/'states.jsonl.gz','rb') as f:
 h=hashlib.sha256()
 for l in f:h.update(l)
 assert h.hexdigest()==manifest['states.jsonl']
def decode(v):
 if not isinstance(v,dict):return v
 if v['__asm_type__']=='dict':return {k:decode(x) for k,x in v['items']}
 if v['__asm_type__'] in ('list','tuple'):return [decode(x) for x in v['items']]
 raise ValueError(v)
def norm(w):
 op,arg=3*w[0]+w[1],3*w[2]+w[3]
 return op,arg%2 if op==2 else (0,2,3)[arg%3] if op==3 else arg
mem={n['uid']:n['mem'][48:] for n in map(decode,start['payload']['nodes'])}; labels={u:[None]*44 for u in mem}; born={u:-1 for u in mem}
G=C.defaultdict(list);T=C.defaultdict(list);A=C.defaultdict(list);B=C.defaultdict(list);P=C.defaultdict(list)
for i,g in enumerate(E['generic_writes']):
 if g['address']>=48:G[g['tick']].append((i,g))
for i,z in enumerate(E['trace']):T[z['tick']].append((i,z))
for i,e in enumerate(E['events']):
 if e[0]=='ALLOC':A[e[1]].append((i,e))
 if e[0]=='BIRTH':B[e[1]].append((i,e))
assert len(E['provenance'])==len(E['copy_checks'])
for i,(p,q) in enumerate(zip(E['provenance'],E['copy_checks'])):
 assert (p['writer'],p['recipient'],p['tick'],p['ptr'],p['instruction_pc'])==(q['writer'],q['recipient'],q['tick'],q['ptr'],q['pc']);P[p['tick']].append((i,p,q))
roots={};sources=C.defaultdict(list);stat=C.Counter();transfer=[];fetches=[];birthrows=[];rootcounts=C.defaultdict(C.Counter);products=[];formation=[];all_self_fetch=[];all_self_products=[];birthstate=[]
# Only exact word origins and native source receipts, not an inference from equal values.
def newroot(kind,i,u,t,a,old,new):
 r=f'{kind}:{i}'; roots[r]=(kind,i,u,t,a,old,new);return r
with gzip.open(D/'states.jsonl.gz','rt') as f:
 for line in f:
  t,ns=json.loads(line); stat['ticks']+=1
  for i,g in G[t]:
   u,a=g['uid'],g['address']-48
   assert mem[u][a]==g['old'],('gate old',t,u,a,mem[u][a],g)
   if g['changed']:
    labels[u][a]=newroot('gate',i,u,t,a+48,g['old'],g['new']);mem[u][a]=g['new'];stat['gate_changes']+=1
  pp=P[t].copy();aa=A[t].copy();bb=B[t].copy()
  for i,z in T[t]:
   u,pc,ptr,op,arg=z['uid'],z['pc'],z['ptr'],z['op'],z['arg']; w=mem[u][pc*4:pc*4+4]
   assert norm(w)==(op,arg),('fetch',t,i,u,pc,w,z)
   stat['fetches']+=1; rr=set(r for r in labels[u][pc*4:pc*4+4] if r)
   for r in sorted(rr):
    ro=roots[r]; cross=u!=ro[2]; alt=w.copy()
    for k in range(4):
     if labels[u][pc*4+k]==r:alt[k]=ro[5]
    local_diff=norm(alt)!=norm(w)
    rootcounts[r]['fetch_cross' if cross else 'fetch_self']+=1
    rootcounts[r]['semantic_cross' if cross else 'semantic_self']+=local_diff
    if cross:fetches.append([r,u,t,i,pc,''.join(map(str,w)),op,arg,int(local_diff)])
    if ro[0]=='self':all_self_fetch.append([r,u,t,i,pc,''.join(map(str,w)),op,arg,int(local_diff),int(cross)])
   if op in (1,6):
    a=ptr if op==1 or arg==8 else arg
    # The receipt is checked against the actual value at this exact trace slot later.
    key=(u,t,pc,op,ptr);sources[key].append((i,a,mem[u][a-48] if 48<=a<92 else None,labels[u][a-48] if 48<=a<92 else None))
   if op==0:
    m=[x for x in aa if x[1][2]==u]
    if m:
     assert len(m)==1; x=m[0];aa.remove(x);v=x[1][3];assert v not in mem;mem[v]=[None]*44;labels[v]=[None]*44
   if op==2:
    m=[x for x in pp if (x[1]['writer'],x[1]['instruction_pc'],x[1]['ptr'],x[1]['selfwrite'])==(u,pc,ptr,arg)]
    assert len(m)<=1,('ambiguous',t,i,m)
    if m:
     j,p,q=m[0];pp.remove(m[0]);v=p['recipient'];a=ptr-48;assert mem[v][a]==p['old'],('write old',t,u,v,a,mem[v][a],p)
     s=q.get('source') or {}; sr=None; sa=None; si=None
     if s.get('op') in (1,6) and 'feedback_product' not in s and s.get('value')==p['new']:
      src=sources[(u,s['tick'],s['pc'],s['op'],s['ptr'])]
      if len(src)==1 and src[0][0]<i and src[0][2]==p['new'] and src[0][1]>=48:si,sa,_,sr=src[0]
     if p['changed']:
      if p['selfwrite']:
       r=newroot('self',j,u,t,ptr,p['old'],p['new']); labels[v][a]=r;stat['self_changes']+=1
       for origin in sorted(rr | ({sr} if sr else set())):
        formation.append([origin,r,u,t,j,i,int(origin in rr),int(origin==sr),int(origin in labels[u]),int(u!=roots[origin][2]),''.join(map(str,w)),ptr])
      else:
       labels[v][a]=sr;stat['child_changes']+=1
       if sr:
        transfer.append([sr,u,v,t,j,si,sa,ptr,p['new'],int(q['actual_read']),int(v in born)])
        rootcounts[sr]['transfer']+=1
       for r in sorted(rr):
        if roots[r][0]=='self':all_self_products.append([r,u,v,t,j,i,ptr,p['new'],int(v in born),int(u!=roots[r][2])])
        if u!=roots[r][2]:
         products.append([r,u,v,t,j,i,ptr,p['new'],int(v in born)]);rootcounts[r]['cross_changed_write']+=1
      mem[v][a]=p['new']
   if op==4:
    m=[x for x in bb if x[1][2]==u]
    if m:
     assert len(m)==1; j,e=m[0];bb.remove(m[0]);v=e[3];assert mem[v]==e[5],('birth',t,e,mem[v]);born[v]=t
     birthstate.append([u,v,t,''.join(map(str,mem[v])),';'.join(r or '-' for r in labels[v])])
     for a,r in enumerate(labels[v]):
      if r:
       birthrows.append([r,u,v,t,a+48,mem[v][a],int(v!=roots[r][2])]);rootcounts[r]['birth_cells']+=1
  assert not pp and not aa and not bb,('unconsumed',t,pp,aa,bb)
  for n in ns:
   assert mem[n[0]]==n[3][48:],('post program',t,n[0],mem[n[0]],n[3][48:]);stat['node_rows']+=1
  for u in set(mem)-{n[0] for n in ns}:del mem[u];del labels[u]
assert stat['ticks']==68488
# Verify raw native selfwrite ledger identity for all 30 actual changed program selfwrites.
sw=[(x['writer'],x['tick'],x['ptr'],x['old'],x['new']) for x in E['selfwrites_all'] if x['band']=='program' and x['changed']]
assert sorted(sw)==sorted((x[2],x[3],x[4],x[5],x[6]) for x in roots.values() if x[0]=='self')
def save(n,h,r):
 with (O/n).open('w',newline='') as f:wr=csv.writer(f,lineterminator='\n');wr.writerow(h);wr.writerows(r)
fields=['fetch_self','semantic_self','transfer','birth_cells','fetch_cross','semantic_cross','cross_changed_write']
save('roots220.csv',['root','kind','ordinal','uid','tick','address','old','new',*fields],[[r,*x,*[rootcounts[r][k] for k in fields]] for r,x in roots.items()])
save('transfers220.csv',['root','writer','recipient','tick','provenance_index','source_trace_index','source_address','target_address','value','actual_same_address_read','post_birth'],transfer)
save('birth_cells220.csv',['root','parent','child','tick','address','value','cross'],birthrows)
save('cross_fetches220.csv',['root','uid','tick','trace_index','pc','word','op','arg','local_semantic_diff'],fetches)
save('cross_products220.csv',['root','writer','recipient','tick','provenance_index','trace_index','address','value','post_birth'],products)
save('formation220.csv',['prior_root','new_root','uid','tick','provenance_index','trace_index','in_executed_word','in_supply','prior_still_in_program','cross','executed_word','target_address'],formation)
save('self_fetches220.csv',['root','uid','tick','trace_index','pc','word','op','arg','local_semantic_diff','cross'],all_self_fetch)
save('self_products220.csv',['root','writer','recipient','tick','provenance_index','trace_index','address','value','post_birth','cross'],all_self_products)
save('birth_versions220.csv',['parent','child','tick','program','last_change_root_labels'],birthstate)
summary={**stat,'root_counts':{k:sum(x[0]==k for x in roots.values()) for k in ['gate','self']},'by_kind':{k:{f:sum(rootcounts[r][f]>0 for r,x in roots.items() if x[0]==k) for f in fields} for k in ['gate','self']},'transfer_rows':len(transfer),'birth_rows':len(birthrows),'cross_fetch_rows':len(fetches),'cross_product_rows':len(products),'formation_rows':len(formation),'self_formation_from_inherited_self':sum(x[0].startswith('self:') and x[9] and x[6] for x in formation)}
(O/'verified220.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps(summary,indent=2))
