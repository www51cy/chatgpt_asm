import sys,runpy,collections
real=sys.setprofile; inner=None; counts=collections.Counter()
def outer(frame,event,arg):
 if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
  n=frame.f_code.co_name
  if n != '_prepare_composition' and (n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical')):raise RuntimeError('native '+n)
  if n in ('derive','input_one','age_one','gate_one'):counts[n]+=1
 if inner:inner(frame,event,arg)
def setprofile(p):
 global inner
 inner=p
 real(outer)
sys.setprofile=setprofile
real(outer)
runpy.run_path(sys.argv[1],run_name='__main__')
real(None)
print('EXTERNAL_FULL_GUARD',dict(counts))
