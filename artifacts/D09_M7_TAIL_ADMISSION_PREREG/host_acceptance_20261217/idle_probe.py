import time,os,json,pathlib,sys
p=pathlib.Path(sys.argv[1]);p.parent.mkdir(exist_ok=False);start=time.monotonic()
with p.open('w') as f:
    for i in range(41):
        f.write(json.dumps({'i':i,'pid':os.getpid(),'elapsed_s':round(time.monotonic()-start,6),'wall_ns':time.time_ns()},sort_keys=True)+'\n');f.flush();os.fsync(f.fileno())
        if i<40:time.sleep(max(0,start+i+1-time.monotonic()))
print('complete 40',flush=True)
