"""Measure API throughput for vector size and parallel requests."""
import os, sys, time, httpx
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
load_dotenv(".env"); B=os.environ["PARAM_API_BASE"]; H={"Authorization":"Bearer "+os.environ["PARAM_API_KEY"]}
txt=lambda n,s: [f"Farmer asked about stem borer control in paddy field number {s}-{i}, spray advice given" for i in range(n)]
def post(body):
    t=time.time(); r=httpx.post(B+"/embeddings",json=body,headers=H,timeout=180); return r, time.time()-t
for dims, bs, workers in [(1024,32,1),(1024,16,4),(1024,32,4),(2048,16,4),(1024,16,8)]:
    t=time.time()
    with ThreadPoolExecutor(workers) as ex:
        res=list(ex.map(lambda i: post({"model":"param2-embedding","input":txt(bs,f"{dims}{bs}{workers}-{i}{time.time()}"),"dimensions":dims}), range(workers*2)))
    ok=sum(r.status_code==200 for r,_ in res); n=ok*bs; T=time.time()-t
    print(f"dims {dims} batch {bs} workers {workers}: {ok}/{len(res)} ok, {n/T:.1f} texts/s; codes {sorted(set(r.status_code for r,_ in res))}", flush=True)
