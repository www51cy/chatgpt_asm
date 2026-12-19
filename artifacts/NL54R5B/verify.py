"""Independent recorded-ledger checks; no additional machine transitions."""
import csv,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((R/n).read_text())
def rows(n):
    with (R/n).open(newline='') as f:return list(csv.DictReader(f))
for line in (R/'dependency/SOURCE_SUBSET.sha256').read_text().splitlines():
    h,n=line.split('  ',1);assert sha(R/'dependency'/n)==h,n
for n,h in [('P11','4ea228237e80cd3811185394378b1c508b70a3017bb430044aeb255ac496f82a'),('P59','d2145bacda4ab64a55c2b5e1a64cbbea6784488be5f047e5aa7674c1e3aec270')]:assert sha(R/'dependency/results'/f'{n}_checkpoint.json')==h
r=load('result.json');u=load('UID41_result.json');c=load('consumed_history_result.json');assert len(r['classes'])==17 and len(r['attributes'])==73 and len(rows('self_access.csv'))==r['static_self_access_sites']==297
for name,begin,end in [('P11',591020,591900),('P59',816049,817126),('UID41',608681,608894)]:
    tick=rows(name+'_ticks.csv');phase=rows(name+'_phases.csv');assert [int(x['tick']) for x in tick]==list(range(begin,end+1))
    assert len(phase)==3*len(tick)
    for i,t in enumerate(tick):
        p=phase[3*i:3*i+3];assert [x['method'] for x in p]==['_update_states','instruction_order','_instr_loop'];assert all(x['tick']==t['tick'] for x in p)
        assert all(len(x[k])==64 for x in p for k in ('before_sha','after_sha'))
assert u['birth_values']==[2,0] and u['reads']==[[608852,28,3,1,2,2],[608854,28,5,1,2,2],[608894,35,3,1,0,0]]
assert u['new_events']==[['RECLAIM',608682,39]] and u['new_checks']==0
v=rows('consumed_history_ticks.csv');assert [int(x['tick']) for x in v]==list(range(608681,620113))
assert all(int(x['native_checks'])-int(x['trim_checks'])==138 for x in v)
assert int(v[-1]['native_checks'])==182 and int(v[-1]['trim_checks'])==44
assert c['removed_consumed_checks']==138 and c['new_checks']==44 and c['new_validated']==[]
assert len(c['births'])==1 and c['births'][0][:5]==['BIRTH',620112,41,42,32] and len(c['births'][0][5])==92
assert c['full_attribute_comparison_cuts']==16
assert r['actual_ticks']+u['actual_ticks']+c['actual_ticks']==62960
assert r['P11']['ticks']+r['P59']['ticks']+u['suffix_ticks']==2173
print('PASS 99 inherited source entries, two checkpoints, 2173 paired observer ticks, 11432 consumed-history suffix ticks, 62960 formal primary ticks')
