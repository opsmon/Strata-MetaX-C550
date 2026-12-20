import os,sys,hashlib,shutil,concurrent.futures,urllib.request,threading,time,json,subprocess
from pathlib import Path
rev='7075570aadec5c33168c9295521d032bc2b83c48'
base='https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/'+rev+'/'
tree={o['path']:o for o in json.load(open("tree.json"))}
files={'Qwen4-35B-A3B-Compact-v3.strata':'8719b8a8062958b26345759020c6f72317ef1a1acd83df2387ca032cf226cbf7','Qwen4-35B-A3B-PLE-Q4.gguf':'2d98fe1c307fa80497dfc5e10ac47afddee0154a210f420431fe51831cda2c60'}
dst=Path('compact')
(dst/'hf/tokenizer-compat').mkdir(parents=True,exist_ok=True)
def get(name,path,lim):
    subprocess.run(['curl','-fLsS','--max-filesize',str(lim),'--retry','2','--max-time','60',base+name,'-o',str(path)],check=True)
    assert path.stat().st_size==tree[name]['size']
    data=path.read_bytes()
    if 'lfs' in tree[name]: assert hashlib.sha256(data).hexdigest()==tree[name]['lfs']['oid']
    else: assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==tree[name]['oid']
for f in ['generation_config.json','tokenizer_config.json','tokenizer.json','chat_template.jinja']:
    get('tokenizer/'+f,dst/('hf' if f=='generation_config.json' else 'hf/tokenizer-compat')/f,18000000)
if '--tokens' in sys.argv:sys.exit(0)
block=64*1024*1024
t=time.time()
def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        while x:=f.read(4194304): h.update(x)
    return h.hexdigest()
def download(name):
    size=tree[name]['size']
    assert tree[name]['lfs']['oid']==files[name]
    final=dst/name
    if final.exists():
        assert digest(final)==files[name]
        return
    path=dst/(name+'.partial')
    if not path.exists():assert shutil.disk_usage('.').free>size+12*1024**3
    fd=os.open(path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    os.ftruncate(fd,size)
    def fetch(i):
        lo=i*block
        hi=min(size,lo+block)-1
        for n in range(4):
            try:
                req=urllib.request.Request(base+name,headers={'Range':f'bytes={lo}-{hi}','User-Agent':'curl/8.5.0'})
                with urllib.request.urlopen(req,timeout=45) as r:
                    if r.status!=206 or r.headers.get('Content-Range')!=f'bytes {lo}-{hi}/{size}':raise ValueError(('range',r.status,r.headers.get('Content-Range')))
                    pos=lo
                    while pos<=hi:
                        x=r.read(min(1024**2,hi-pos+1))
                        if not x:raise EOFError
                        assert os.pwrite(fd,x,pos)==len(x)
                        pos+=len(x)
                return hi-lo+1
            except Exception as e:
                if n==3:raise
                print('retry',i,type(e).__name__,flush=True)
                time.sleep(n+1)
    n=0
    print('begin',name,size,flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        jobs=[pool.submit(fetch,i) for i in range((size+block-1)//block)]
        for k,f in enumerate(concurrent.futures.as_completed(jobs)):
            n+=f.result()
            if k%16==0:print(round(n/1e9,2),'GB',round(time.time()-t,1),'s',flush=True)
    os.close(fd)
    assert n==size and digest(path)==files[name]
    os.rename(path,final)
    print('verified',name,round(time.time()-t,1),flush=True)
for f in files:download(f)
