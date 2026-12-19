import csv,json,ast,collections
from pathlib import Path
R=Path(__file__).resolve().parent; E=R/'evidence'
def load(n):return json.loads((E/n).read_text())
ledger=[];summary={};unique=set()
for n in ('nl52','nl53','nl71'):
 p=load(n+'_products.json');reads=load(n+'_reads.json');births={b['child']:b for b in load(n+'_births.json')}
 watch={(59,a) for a in range(85,92)}|{(58,0)} if n=='nl71' else {(int(x['child']),int(x['address'])) for x in csv.DictReader((E/(n+'_watch.csv')).open()) if int(x['child']) in {38,39,41,42,43,44,45}}
 by=collections.defaultdict(list)
 for x in reads:by[x['uid'],x['address']].append(x)
 for x in p:
  u,a=x['child'],x['address']; rr=sorted(by[u,a],key=lambda v:v['tick']); assert births[u]['memory'][a]==x['birth_value'];assert x['retained_value'] and x['source_matches'];assert all(v['birth_tick']==x['tick'] and v['birth_value']==x['birth_value'] for v in rr)
  first=rr[0] if rr else None; status='outside_watch' if (u,a) not in watch else 'no_observed_data_read' if not rr else 'value_unchanged_to_first_read' if first['changes']==0 else 'changed_before_first_read'
  if rr:assert (u,a) in watch
  key=(x['tick'],x['parent'],u,a,x['source_tick'],x['write_tick'],x['birth_value'],births[u]['program_sha']);unique.add(key)
  ledger.append(dict(history=n,**x,watched=int((u,a) in watch),status=status,first_read=first['tick'] if first else None,first_change=first['first_change'] if first else None,first_read_value=first['post_reg'] if first else None,read_count=len(rr),unchanged_reads=sum(v['changes']==0 for v in rr)))
 rows=[x for x in ledger if x['history']==n];summary[n]=dict(products=len(rows),status=dict(collections.Counter(x['status'] for x in rows)),matched_reads=sum(x['read_count'] for x in rows),unchanged_reads=sum(x['unchanged_reads'] for x in rows))
with (R/'lifecycle.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ledger[0].keys());w.writeheader();w.writerows(ledger)
# Static inventory, not an exhaustive dependency closure: all memory subscript sites in actual frozen core.
base=R/'dependency/nl71/asm_core/_bootstrap';sites=[]
for f in sorted(base.glob('*.py')):
 for x in ast.walk(ast.parse(f.read_text())):
  if isinstance(x,ast.Subscript) and isinstance(x.value,ast.Attribute) and x.value.attr=='mem':sites.append(dict(file=f.name,line=x.lineno,access=type(x.ctx).__name__,expression=ast.unparse(x)))
sites.sort(key=lambda x:(x['file'],x['line'],x['expression']));(R/'memory_sites.json').write_text(json.dumps(sites,indent=2))
summary['total_rows']=len(ledger);summary['distinct_event_keys']=len(unique);summary['static_sites']=len(sites);summary['scope']='archived natural observations; no new VM ticks; no-read is not no-use; changes are value changes not write versions; event key dedup is not independent history proof'
(R/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
