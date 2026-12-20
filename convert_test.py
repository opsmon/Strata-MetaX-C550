from pathlib import Path
import numpy as np, tempfile, sys
sys.path.insert(0,"src/terminal/tools")
from _paths import add_gguf_py
add_gguf_py()
import gguf, qwen4_strata_reader as q4s
from gguf.quants import quantize
s=Path('src/terminal/tools/stream_convert.py').read_text()
exec(s[s.index("def bf16("):s.index("ents = meta.")])
exec(s[s.index("def put_chunked("):s.index('put_chunked("token_embd.weight"')])
n_t=0
with tempfile.TemporaryDirectory() as d:
    for fmt in ["S4_K","S8_K","BF16"]:
        rows,width=2097,512
        size=rows*width//256*q4s.SB_BYTES[fmt] if fmt!='BF16' else rows*width*2
        raw=np.random.default_rng(315).integers(0,96,size=size,dtype=np.uint8)
        if fmt=="BF16":raw[1::2]=61
        else:raw[1::q4s.SB_BYTES[fmt]]=32
        S=q4s.Strata.__new__(q4s.Strata)
        S.sec={1:[0,size]}
        S.mm=raw
        S.e8p=None
        S.tensors={'W':dict(shape=[rows,width],format=fmt,bytes=size,offset=0)}
        paths=[]
        for stream in [False,True]:
            paths.append(Path(d)/str(stream))
            w=gguf.GGUFWriter(str(paths[-1]),arch="qwen4exp",use_temp_file=stream)
            w.data_alignment=16384
            w.add_tensor('x',np.zeros((64,),np.float32))
            for typ in [gguf.GGMLQuantizationType.BF16, gguf.GGMLQuantizationType.Q8_0]:
                if stream:
                    put_chunked(typ.name,'W',typ)
                else:
                    a=unrot(S.get('W'))
                    w.add_tensor(typ.name,bf16(a).view(np.uint8) if typ.name=='BF16' else quantize(a,typ),raw_dtype=typ)
            w.write_header_to_file()
            w.write_kv_data_to_file()
            w.write_tensors_to_file()
            w.close()
        assert paths[0].read_bytes()==paths[1].read_bytes()
        print(fmt, paths[0].stat().st_size,"bytes matched")
