import sys,pathlib
W=pathlib.Path('.').resolve();sys.path.insert(0,str(W/'audit_r19/replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r18_dual_role_conflict_composition as P
P.C.ARCHIVE_DEFAULT=W/'audit_r9/verified_archive'
sys.argv=[str(P.__file__),'--archive',str(P.C.ARCHIVE_DEFAULT),'--d-r9',str(W/'audit_r9/d_r9_increment_result.json'),'--workers','6','--out',str(W/'audit_r19/reproduced.json')]
if __name__=='__main__':P.main()
