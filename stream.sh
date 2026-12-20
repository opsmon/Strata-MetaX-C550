set -eu
export Q4S_ROT=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
D=/test/compact
T=/test/src/terminal/tools
M=$D/Qwen4-35B-A3B-Compact-v3.strata
P=$D/Qwen4-35B-A3B-PLE-Q4.gguf
date -u
python -u "$T/stream_convert.py" --strata "$M" --hf-dir "$D/hf" --ple-gguf "$P" --out "$D/Compact.gguf" >convert.log 2>&1
date -u
du -h "$D/Compact.gguf"
python -u "$T/iq_pack.py" --gguf "$D/Compact.gguf" --out "$D/pack" --compat-bf16 >pack.log 2>&1
date -u
python "$T/qwen4_strata_pack_fix.py" "$D/pack" --q4s --strata "$M"
python "$T/extract_qwen4_strp.py" --strata "$M" --out "$D/profile.bin"
du -sh "$D/pack"
df -h .
date -u
