"""Read-only existing CSV matrix adapter, exact full checkpoint recapture."""
from pathlib import Path
import run148 as q
from state_matrix import capture_node_tables,write_table,read_memory_csv,MEMORY_FIELDS,EXECUTION_FIELDS
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from verify148 import load
P=Path(__file__).resolve().parent

def main():
    _,_,_,make,restore=q.prepare();_,_,fresh=q.r.prepare()
    for label,folder,factory,start in [('arc',q.SOURCE,lambda:fresh(AllocationArcContinuityPool),q.CUT+1),('exchange',q.OUT/'exchange',make,q.CUT+1),('ablation',q.OUT/'ablation',make,25801)]:
        cp=q.r.read_checkpoint(folder/'end.json');pool=restore(cp,factory)
        rows,ex=capture_node_tables(pool,run_id=cp['payload']['run_id'],tick=q.END)
        write_table(P/(label+'_end_memory.csv'),rows,MEMORY_FIELDS);write_table(P/(label+'_end_execution.csv'),ex,EXECUTION_FIELDS)
        ids,mat=read_memory_csv(P/(label+'_end_memory.csv'));states,_=load(folder,start)
        assert list(ids)==[n[0] for n in states[q.END]] and [list(row) for row in mat]==[n[3] for n in states[q.END]]
        assert q.r.capture_checkpoint(pool,run_id=cp['payload']['run_id'])==cp
        print(label,len(ids),len(ids)*92,'CSV roundtrip and exact checkpoint PASS')
if __name__=='__main__':main()
