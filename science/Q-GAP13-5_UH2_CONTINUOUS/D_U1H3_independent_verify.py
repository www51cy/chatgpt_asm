"""Read-only independent audit of pinned run200, no machine imports/steps."""
import collections as C, gzip, hashlib, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
P=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
def load(n): return json.load(gzip.open(P/(n+'.gz'),'rt'))
def sha(b): return hashlib.sha256(b).hexdigest()
def nodes(row): return {n[0]:n for n in row}
e=load('events.json')
birth={x[3]:x for x in e['events'] if x[0]=='BIRTH'}
alloc={x[3]:x for x in e['events'] if x[0]=='ALLOC'}
tr=C.defaultdict(list)
for t in e['trace']: tr[t['tick'],t['uid'],t['pc']].append(t)
writes=[w for w in e['provenance'] if w['recipient'] in birth and 48<=w['ptr']<92 and w['tick']<birth[w['recipient']][1]]
watched=set()
for w in writes: watched.update([w['tick']-1,w['tick']])
for c,b in birth.items(): watched.update([alloc[c][1],b[1]-1,b[1],b[1]+1])
for t in e['trace']:
 if t['uid'] in (6,7,8,9): watched.update([t['tick']-1,t['tick']])
watched.update([25579,25580,25581,25582,25793,25794,23055,23056])
S={}
with gzip.open(P/'states.jsonl.gz','rt') as f:
 for i,line in enumerate(f):
  k,row=json.loads(line); assert k==i
  if k in watched: S[k]=nodes(row)
 assert i==68487
with gzip.open(P/'attempts.jsonl.gz','rt') as f:
 for i,line in enumerate(f):
  assert json.loads(line)==(['attempt' if i%2==0 else 'done',i//2])
 assert i==136975
raw={}
for line in (P/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(); p=P/n; b=p.read_bytes() if p.exists() else gzip.open(P/(n+'.gz'),'rb').read(); assert sha(b)==h;raw[n]=h
rows=[]
for c,b in birth.items():
 t,par=b[1:3]; q=S[alloc[c][1]][c]; assert q[3]==[None]*92 and q[5] is False
 ws=[w for w in writes if w['recipient']==c]; last={w['ptr']:w for w in ws}; assert set(last)==set(range(48,92)) and all(w['writer']==par and w['selfwrite']==0 for w in ws)
 assert [last[a]['new'] for a in range(48,92)]==b[5]==S[t][c][3][48:92]
 assert not S[t-1][c][5] and S[t][c][5]
 cnt=C.Counter()
 for w in ws:
  k,a=w['tick'],w['ptr']; matches=[x for x in tr[k,par,w['instruction_pc']] if x['op']==2 and x['arg']==0 and x['ptr']==a and x['reg']==w['new'] and x['child']==c]
  cnt['write_trace_match']+=bool(matches)
  cnt['recipient_pre_old_match']+=S[k-1][c][3][a]==w['old']
  cnt['recipient_post_new_match']+=S[k][c][3][a]==w['new']
  cnt['source_diff_parent_same_cell_pre']+=S[k-1][par][3][a]!=w['source_value']
  cnt['source_diff_parent_same_cell_post']+=S[k][par][3][a]!=w['source_value']
 rows.append(dict(child=c,parent=par,birth=t,writes=len(ws),**cnt))
def raw_word(mem,pc): return tuple(mem[48+pc*4:52+pc*4])
def short(n): return dict(mem0=n[3][0],ptr=n[7],reg=n[8],pc=n[6],word0=n[3][48:52])
pairs=[]
for c in (7,9):
 b=birth[c]; t,par=b[1:3]; cm=S[t][c][3]; pm=S[t-1][par][3]
 shared={pc for pc in range(11) if raw_word(cm,pc)==raw_word(pm,pc)}
 gate={(w['tick'],w['uid']) for w in e['generic_writes'] if w['address']>=48 and w['changed']}
 def recorded(u):
  xs=[x for x in e['trace'] if x['uid']==u and x['tick']>=t]
  counts=C.Counter(); 
  for x in xs:
   k,pc=x['tick'],x['pc']
   if pc not in shared or k-1 not in S or u not in S[k-1] or u not in S[k] or (k,u) in gate: continue
   pre,post=S[k-1][u],S[k][u]
   if raw_word(pre[3],pc)==raw_word(post[3],pc)==raw_word(cm,pc):
    counts[(pc,x['op'],x['arg'])]+=1
  return xs,counts
 p,pc=recorded(par); q,qc=recorded(c)
 pairs.append(dict(child=c,parent=par,shared_birth_pcs=sorted(shared),parent_trace=len(p),child_trace=len(q),same_birth_word_effective_signature_both=[dict(pc=k[0],op=k[1],arg=k[2],parent_count=pc[k],child_count=qc[k]) for k in sorted(pc.keys()&qc.keys())],child_shared_pc_trace=sorted({x['pc'] for x in q if x['pc'] in shared}),first_child_trace=q[0],child_birth=short(S[t][c]),child_first_after=short(S[q[0]['tick']][c]),parent_gate_after=sum(1 for w in e['generic_writes'] if w['uid']==par and w['tick']>=t and w['address']>=48 and w['changed'])))
chain=[]
for k in range(25579,25583):
 p=S[k][8];q=S[k][9];chain.append(dict(tick=k,parent_ptr=p[7],parent_reg=p[8],parent_cell49=p[3][49],parent_cell90=p[3][90],child_cell49=q[3][49],child_cell90=q[3][90],child_word0=q[3][48:52],trace=[x for x in e['trace'] if x['uid']==8 and x['tick']==k]))
child7_pc0_writes=[dict(tick=w['tick'],ptr=w['ptr'],new=w['new'],parent_same_cell_before=S[w['tick']-1][6][3][w['ptr']],parent_same_cell_after=S[w['tick']][6][3][w['ptr']]) for w in writes if w['recipient']==7 and w['ptr']<52]
def effects(u,t):
 return dict(provenance_by_pc_recipient=[dict(pc=k[0],recipient=k[1],count=v) for k,v in sorted(C.Counter((x['instruction_pc'],x['recipient']) for x in e['provenance'] if x['writer']==u and x['tick']>=t).items())],selfwrites_by_pc_band_changed=[dict(pc=k[0],band=k[1],changed=k[2],count=v) for k,v in sorted(C.Counter((x['pc'],x['band'],x['changed']) for x in e['selfwrites_all'] if x['writer']==u and x['tick']>=t).items())])
pc5_productive_reuse=[]
for u,c in [(6,7),(7,8)]:
 ws=[w for w in writes if w['writer']==u and w['recipient']==c and w['instruction_pc']==5]
 same=[]
 for w in ws:
  k=w['tick']
  if raw_word(S[k-1][u][3],5)==raw_word(S[k][u][3],5)==tuple(birth[7][5][20:24]) and any(x['op']==2 and x['arg']==0 and x['ptr']==w['ptr'] and x['reg']==w['new'] for x in tr[k,u,5]):
   same.append(w)
 pc5_productive_reuse.append(dict(writer=u,recipient=c,program_writes_at_pc5=len(ws),matched_birth_word_both_sides_and_effective_write=len(same),last_write_example=same[-1] if same else None))
out=dict(pc5_productive_reuse=pc5_productive_reuse,child7_pc0_writes=child7_pc0_writes,postbirth_effects={str(u):effects(u,t) for u,t in [(6,23055),(7,23055),(8,25793),(9,25793)]},native_calls=0,raw_sha256=raw,states=68488,attempt_done_pairs=68488,trace_rows=len(e['trace']),births=len(birth),allocs=len(alloc),alternate_branch_events=len(e['alternate_branch_events']),all_birth_program_writes=rows,pairs=pairs,child9_read_write_chain=chain,child9_last_pc0_writes=[w for w in writes if w['recipient']==9 and w['ptr']<52],old_function_identity_proven=False)
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
