#!/bin/bash
# Execute once in the isolated MACA build container, working directory /test.
set -eo pipefail
source /test/env.sh
test ! -e build6 || { echo "Expected a clean build directory"; exit 1; }
test -d src/engine
export CUBRIDGE_HOME=/test/bridge6
export PATH=/test/pkg/cmake/data/bin:/opt/conda/bin:/opt/maca/tools/cu-bridge/tools:/opt/maca/mxgpu_llvm/bin:/opt/maca/bin:/usr/bin:/bin
export CUCC_CMAKE_ENTRY=2
cmake_maca -S src/engine -B build6 -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_GEOMETRY=q4_lite -DSTRATA_Q4S=ON -DSTRATA_BUILD_TESTS=OFF -DCMAKE_CUDA_ARCHITECTURES=70 -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_USER_MAKE_RULES_OVERRIDE_CUDA=/test/cuda20.cmake -DSTRATA_BUILD_INKLING2=OFF -DSTRATA_BUILD_INKLING=OFF -DSTRATA_BUILD_LING32=OFF -DCMAKE_CUDA_FLAGS=--offload-arch=xcore1002
sed -i 's/^CUDA_FLAGS = /CUDA_FLAGS = -include \/test\/mc_compat.hpp /' build6/CMakeFiles/strata_kernels.dir/flags.make
sed -i 's/-DSTRATA_HAVE_QWEN35=1 //g' build6/CMakeFiles/strata.dir/flags.make
sed -i 's/libstrata_qwen35.a //g' build6/CMakeFiles/strata.dir/link.txt
sed -i '/^strata: libstrata_qwen35.a$/d' build6/CMakeFiles/strata.dir/build.make
sed -i '/^CMakeFiles\/strata.dir\/all: CMakeFiles\/strata_qwen35.dir\/all$/d' build6/CMakeFiles/Makefile2
sed -i 's/-O3 /-O1 /' build6/CMakeFiles/strata.dir/flags.make
sed -i "/^CUDA_FLAGS/s/-O3 /-O1 /" build6/CMakeFiles/*/flags.make
make_maca -C build6 -k -j3 strata
make_maca -C build6 -k -j3 ple_iq4nl_dequant_test native_moe_gated_test
