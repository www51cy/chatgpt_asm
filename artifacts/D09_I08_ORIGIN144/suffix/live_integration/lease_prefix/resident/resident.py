"""Read-only batches. Callback only for synchronous fault injection in the trial."""
def require(ok,why):
    if not ok:raise ValueError(why)
class Window:
    def __init__(self,a):
        self.a=a
        r=a.act('recover')
        self.t=r['token'].copy();self.status=r['status']
        require((self.t['u'],self.t['a'],self.t['v'],self.status) in
                [(2244,2244,4620,'READY'),(2448,2448,5040,'BUDGET_END')],'extent')
        self.proc=a.proc;self.reader=a.reader;self.version=a.db_version
        self.head=a.worker_head.copy()
        self.check()
    def check(self):
        a=self.a
        require(a.proc is self.proc and self.proc.poll() is None,'worker')
        require(a.verified and a.reader is self.reader,'session')
        self.reader.guard()
        require(a.db_version==self.version==a.l.one('pragma data_version')[0],'version')
        require(a.l.state()==self.t and a.worker_head==self.head and not self.t['locked'],'state')
    def read(self,start,inject=None):
        require(2177<=start<=self.t['u']-16 and (start-1)%17==0,'range')
        result=[]
        for i in range(start,start+17):
            self.check()
            r=self.a.act('receipt',i)
            require(r['token']==self.t and r['status']==self.status and r['row']['index']==i
                    and r['digest']==self.a.snap_units[i],'receipt')
            result.append(r)
            if inject and i==start+7:inject()
        self.check()
        return result
