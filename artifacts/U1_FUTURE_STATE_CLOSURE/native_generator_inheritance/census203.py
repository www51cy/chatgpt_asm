"""All birth self-WRITE words and native material-version witnesses, no steps."""
import collections,csv,gzip,hashlib,json,sys
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
R=Path(sys.argv[1]); O=Path(sys.argv[2]); A=R/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
for line in (A/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(None,1);p=A/n;assert hashlib.sha256(p.read_bytes() if p.exists() else gzip.decompress((A/(n+'.gz')).read_bytes())).hexdigest()==h,n
E=json.load(gzip.open(A/'events.json.gz')); B={x[3]:x for x in E['events'] if x[0]=='BIRTH'}
changes=collections.defaultdict(list); by=collections.defaultdict(list); trace=collections.defaultdict(list)
for z in E['generic_writes']:
 if z['changed']:changes[z['uid'],z['address']].append((z['tick'],'gate',z['new']))
for z in E['provenance']:
 if z['changed']:
  changes[z['recipient'],z['ptr']].append((z['tick'],'native',z['new']));by[z['recipient'],z['ptr']].append(z)
for z in E['trace']+E['flow_events']:trace[z['tick'],z['uid'],z['pc']].append(z)
S=[z for z in E['selfwrites_all'] if z['changed'] and z['band']=='program']; wanted={z['tick'] for z in S}|{z['tick']-1 for z in S}|{z[1] for z in B.values()}|{25359,25360,25361,27421,27798,27799,32624}; states={}; k=0
with gzip.open(A/'states.jsonl.gz','rt') as f,gzip.open(A/'attempts.jsonl.gz','rt') as a:
 for line in f:
  t,rr=json.loads(line);assert t==k;k+=1;assert json.loads(next(a))==['attempt',t] and json.loads(next(a))==['done',t]
  if t in wanted:states[t]={r[0]:r for r in rr}
 assert k==68488 and not a.read()
words=[]; selfw=[]
for u,b in B.items():
 for pc in range(11):
  a=48+4*pc;word=b[5][4*pc:4*pc+4];assert states[b[1]][u][3][a:a+4]==word
  op,arg=decode_code(word)
  if op!=2 or arg%2!=1:continue
  sources=[]
  for i,v in enumerate(word,a):
   events=sorted((x for x in changes[u,i] if x[0]<=b[1]),key=lambda x:x[0]);last=events[-1];assert last[2]==v
   ps=[z for z in by[u,i] if z['tick']==last[0] and z['writer']==b[2] and not z['selfwrite'] and z['new']==v]
   sources.append(dict(address=i,value=v,last_change=last,parent_write=ps[0] if last[1]=='native' and len(ps)==1 else None))
  words.append(dict(uid=u,parent=b[2],birth=b[1],pc=pc,word=word,all_parent_written=all(s['parent_write'] is not None for s in sources),sources=sources))
for z in S:
 u,t,pc=z['writer'],z['tick'],z['pc'];b=B[u];a=48+4*pc;w=states[t-1][u][3][a:a+4];bw=b[5][4*pc:4*pc+4];assert states[t][u][3][z['ptr']]==z['new'];assert states[t-1][u][3][z['ptr']]==z['old']; tr=trace[t,u,pc]; assert len(tr)==1 and (tr[0]['op'],tr[0]['arg'])==(2,1); assert (decode_code(w)[0],decode_code(w)[1]%2)==(2,1)
 same_tick=any(x[0]==t for i in range(a,a+4) for x in changes[u,i]); changed=[(i,x) for i in range(a,a+4) for x in changes[u,i] if b[1]<x[0]<=t]
 # Require inherited opcode cells continuous; operand can change and this is not full-word continuity.
 op_changes=[(i,x) for i,x in changed if i<a+2]
 selfw.append(dict(uid=u,tick=t,pc=pc,target=z['ptr'],old=z['old'],new=z['new'],birth_word=bw,pre_word=w,same_tick_word_change=same_tick,continuous_full_word=not changed and w==bw,continuous_opcode=not op_changes and w[:2]==bw[:2] and decode_code(bw)[0]==2,postbirth_word_changes=changed))
# Explicit origin and true READ/WRITE copy, not just same value.
x=next(z for z in S if z['tick']==25356);assert (x['writer'],x['ptr'],x['old'],x['new'])==(8,48,2,0)
assert states[25359][8][3][48]==states[25360][8][3][48]==0
c=next(z for z in E['copy_checks'] if z['tick']==25361 and z['writer']==8);assert c['actual_read'] and c['source']==dict(op=1,pc=7,ptr=48,tick=25360,value=0) and c['recipient']==9 and c['ptr']==48
assert len([z for z in by[9,48] if z['tick']<=27519])==1 and not [z for z in changes[9,48] if 25361<z[0]<=27793]
assert B[9][5][:4]==[0,2,1,0] and states[27421][9][3][48:52]==[0,2,1,0]
assert B[10][1]==26182 and B[11][1]==32624
out=dict(ticks=k,births=len(B),birth_selfwrite_words=words,selfwrites=selfw,full_word_counts=dict(collections.Counter(z['uid'] for z in selfw if z['continuous_full_word'])),opcode_counts=dict(collections.Counter(z['uid'] for z in selfw if z['continuous_opcode'])),transfer=c,origin=x)
O.mkdir(exist_ok=True,parents=True);(O/'evidence203.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
with (O/'generators203.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['uid','tick','pc','target','old','new','birth_word','pre_word','continuous_full_word','continuous_opcode','same_tick_word_change']);w.writerows([[z[k] for k in ['uid','tick','pc','target','old','new','birth_word','pre_word','continuous_full_word','continuous_opcode','same_tick_word_change']] for z in selfw])
print(json.dumps({k:v for k,v in out.items() if k not in ('birth_selfwrite_words','selfwrites')},sort_keys=True))
