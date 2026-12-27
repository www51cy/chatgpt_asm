import os, sys
log = os.environ['D_UH2_TRACE_LOG']
def rec(s):
    with open(log, 'a', encoding='utf-8') as f: f.write(s+'\n')
def trace(frame, event, arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit','shared_prepare'):
            rec('FORBIDDEN '+str(os.getpid())+' '+n)
            os._exit(97)
    return None
rec('ARMED '+str(os.getpid()))
sys.settrace(trace)
