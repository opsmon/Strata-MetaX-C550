from pathlib import Path
import re
p=Path("src/terminal/tools/qwen4_strata_to_gguf.py")
s=p.read_text()
s=s.replace('arch="qwen4exp")','arch="qwen4exp",use_temp_file=True)')
s=re.sub(r'^ +keep[.]append.*$', '', s, flags=re.M)
s=s.replace('put_bf16("token_embd.weight", unrot(S.get(LM + "embed_tokens.weight")))', '''def put_chunked(dest, name, typ):
    global n_t
    original = S.tensors[name]
    rows, width = original['shape']
    stride, remainder = divmod(original['bytes'], rows)
    assert not remainder and width % 256 == 0 and w.temp_file is not None
    cols = width*2 if typ==gguf.GGMLQuantizationType.BF16 else width//32*34
    size = cols*rows
    w.add_tensor_info(dest,(rows,cols),np.dtype('uint8'),size,raw_dtype=typ)
    start = w.temp_file.tell()
    try:
        for i in range(0,rows,1024):
            n = min(rows-i,1024)
            S.tensors[name]=dict(original,shape=[n,width],bytes=n*stride,offset=original['offset']+i*stride)
            a=unrot(S.get(name))
            if typ==gguf.GGMLQuantizationType.BF16:
                b=bf16(a).view(np.uint8)
            else:
                b=quantize(a,typ)
            assert b.nbytes==n*cols
            np.ascontiguousarray(b).tofile(w.temp_file)
    finally:
        S.tensors[name]=original
    assert w.temp_file.tell()-start==size
    w.write_padding(w.temp_file,size)
    n_t+=1

put_chunked("token_embd.weight", LM + "embed_tokens.weight",gguf.GGMLQuantizationType.BF16)''')
s=s.replace('put_mat("output.weight", unrot(S.get("lm_head.weight")), q8=True)','put_chunked("output.weight", "lm_head.weight",gguf.GGMLQuantizationType.Q8_0)')
assert s.count("put_chunked(")==3 and "use_temp_file=True" in s
compile(s,"stream_convert.py","exec")
p.with_name("stream_convert.py").write_text(s)
