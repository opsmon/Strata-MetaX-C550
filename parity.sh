set -euo pipefail
source /test/env.sh
cd /test/build6
sed 's/cudaGraphInstantiate(\&exec, graph, 0)/cudaGraphInstantiate(\&exec, graph, nullptr, nullptr, 0)/' ../src/engine/src/kernels/q4s_parity.cpp >q4s_parity_mc.cpp
python - <<'PY'
import shlex, subprocess
from pathlib import Path
base=Path("CMakeFiles/ple_iq4nl_dequant_test.dir")
flags={k:shlex.split(v) for k,v in (s.split(' = ',1) for s in (base/"flags.make").read_text().splitlines() if s.startswith('CXX_'))}
link=shlex.split((base/'link.txt').read_text())
subprocess.run([link[0],*flags["CXX_DEFINES"],*flags["CXX_INCLUDES"],"-I/test/src/engine/src/q4lite","-O1","-std=c++20","-c","q4s_parity_mc.cpp","-o","q4s_parity_mc.o"],check=True)
if Path("libstrata_kernels_cpu.a").exists():
    args=link[link.index("-o")+2:]
    i=args.index("libstrata_kernels.a")+1
    args[i-1:i]=['CMakeFiles/strata_kernels.dir/src/kernels/cuda/q4s_expert.cu.o','libstrata_kernels_cpu.a','libstrata_zstd_dec.a']
    subprocess.run([link[0],"q4s_parity_mc.o","-o","q4s_parity_mc",*args],check=True)
PY
