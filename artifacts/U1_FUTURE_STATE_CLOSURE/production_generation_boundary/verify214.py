"""Post-hoc four-arm gate proposal/selection audit; zero machine steps."""
import csv, gzip, hashlib, json, sys
from pathlib import Path
T = Path(__file__).resolve().parent
F = T.parent
for name in ('production_control_product', 'generator_supplier_coexistence', 'production_opportunity_closure'):
    sys.path.insert(0, str(F / name))
from run206 import exact, load
from segment205 import load_end
from checkpoint import capture_checkpoint, _canonical_bytes
from asm_core.state import unpack, flat
from asm_core._bootstrap.isa import decode_code
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as B

ARMS = ('keep', 'restore54', 'restore61', 'restore_both')
START, END = 20008, 20556
R = F / 'productive_relation_reception/run210'

def sha(b): return hashlib.sha256(b).hexdigest()
def digest(path): return sha(path.read_bytes())
def only(seq):
    assert len(seq) == 1, seq
    return seq[0]
def save(name, header, rows):
    with (T / name).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)
def uid3(rows): return only([n for n in rows if n[0] == 3])
def main():
    root_count = 0
    for line in (R / 'SHA256SUMS').read_text().splitlines():
        expected, name = line.split(None, 1); p = R / name
        if p.is_file(): actual = digest(p)
        else: actual = sha(gzip.decompress(Path(str(p) + '.gz').read_bytes()))
        assert expected == actual, name
        root_count += 1
    assert root_count == 32
    common = load(R / 'keep/seg00/start.json.gz')
    projections, summaries, checks = [], [], {}
    baseline = None
    for arm in ARMS:
        d = R / arm / 'seg00'; start = load(d / 'start.json.gz'); end = load_end(d)
        p = exact(start, B); endp = exact(end, B)
        ref = exact(common, B)
        for a in ((54,) if arm == 'restore54' else (61,) if arm == 'restore61' else (54,61) if arm == 'restore_both' else ()):
            ref.nodes[3].mem[a] = 1
        assert _canonical_bytes(capture_checkpoint(ref, run_id=start['payload']['run_id'])) == _canonical_bytes(start)
        assert p._next_tick == START and endp._next_tick == END
        events = {k:v['records'] for k,v in load(d / 'events.json.gz').items()}
        assert not events['joint_events']
        states = dict(map(json.loads, gzip.open(d / 'states.jsonl.gz', 'rt')))
        assert list(states) == list(range(START, END))
        if baseline is None:
            baseline = states
            historical = {t:r for t,r in map(json.loads,gzip.open(F/'coexisting_branch_condition/run200/states.jsonl.gz','rt')) if START <= t < END}
            assert historical == states
        same = sum(uid3(states[t])[3][:48] == uid3(baseline[t])[3][:48] for t in states)
        first = next((t for t in states if uid3(states[t])[3][:48] != uid3(baseline[t])[3][:48]), None)
        prev = p.nodes[3].mem[:48]; out = []
        for t in states:
            n = uid3(states[t]); assert n[5]
            x = flat(p.step_fn(unpack(prev), p.input_tape[t])); h = hashlib.sha256(bytes(x)).digest()
            hit = int.from_bytes(h[:8], 'big') % 27 == 0
            a = int.from_bytes(h[8:16], 'big') % 92; v = int.from_bytes(h[16:24], 'big') % 3
            gates = [g for g in events['generic_writes'] if g['uid']==3 and g['tick']==t]
            blocks = [g for g in events['blocks'] if g['uid']==3 and g['tick']==t]
            assert len(gates)+len(blocks) == int(hit)
            if hit:
                g = only(gates + blocks); assert (g['address'],g['new']) == (a,v)
                if gates: assert g['state_sha256'] == h.hex()
                r = [arm,t,a,v,h.hex(),'blocked' if blocks else 'changed' if g['changed'] else 'unchanged',g['old']]
                out.append(r); projections.append(r)
            prev = n[3][:48]
        j = only([r for r in out if r[1]==20144]); assert j[2:4]==[56,2] and j[5:] == ['changed',0]
        assert decode_code(uid3(states[20144])[3][56:60])==(8,4)
        sel = only([r for r in out if r[1]==20091]); assert sel[2:4]==[73,2] and sel[6]==1
        pending = arm in ('keep','restore54')
        inherited = [e for e in events['inherited_seal_events'] if e['key'][0]==3]
        assert [e['kind'] for e in inherited] == (['grant','block','release'] if pending else [])
        if pending:
            assert inherited[0]['tick']==20013 and inherited[0]['key']==[3,4,6] and inherited[0]['birth']==20007
            assert inherited[1]['tick']==20091 and inherited[1]['address']==73
            assert inherited[2]['tick']==20554
        assert sel[5] == ('blocked' if pending else 'changed')
        word = uid3(states[20091])[3][72:76]; op,arg = decode_code(word)
        assert (op,arg)==((4,7) if pending else (5,7))
        q = only([e for e in events['trace'] if e['uid']==3 and e['tick']==20093]); assert q['pc']==6 and (q['op'],q['arg'])==(op,arg)
        deliveries = [e for e in events['copy_checks'] if e['writer']==3 and e['recipient']==4 and e['ptr']==56 and e['tick']==20294 and e['actual_read'] and e['source']['value']==2 and e['source']['tick']==20292]
        births = [e for e in events['events'] if e[0]=='BIRTH' and e[2]==3]
        assert len(deliveries)==len(births)==int(pending)
        if pending: assert births[0][1:4]==[20555,3,4] and births[0][5][8:12]==[2,2,1,1]
        summaries.append([arm, len(states), same, first, len(out), sum(r[5]=='blocked' for r in out), j[4],sel[4],sel[5],''.join(map(str,word)),op,arg,len(deliveries),len(births)])
        checks[arm] = {'start':start['sha256'],'end':end['sha256'],'events':len(events),'matrix_restore':True}
    assert len(projections)==94
    assert [r[2] for r in summaries]==[548,548,430,430]
    assert [r[4] for r in summaries]==[23,23,24,24]
    assert len(set(r[6] for r in summaries))==len(set(r[7] for r in summaries))==1
    save('gate_projection214.csv',['arm','tick','address','proposed_value','state_sha256','outcome','old'],projections)
    save('arms214.csv',['arm','archived_rows','uid3_content_equal_rows','first_content_difference','gate_proposals','blocks','jump_input_sha256','seal_input_sha256','seal_gate_outcome','seal_word_after','actual_pc6_op','actual_pc6_arg','jump_delivery','birth'],summaries)
    result={'section':214,'new_machine_steps':0,'source_manifest_entries':root_count,'archived_arm_ticks':4*(END-START),'gate_proposals':len(projections),'common_content_through':20437,'checkpoints':checks,'gate_projection_sha256':digest(T/'gate_projection214.csv'),'arms_sha256':digest(T/'arms214.csv')}
    (T/'verified214.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,ensure_ascii=False))
if __name__ == '__main__': main()
