#pragma once
#include <cuda_runtime.h>
__device__ __forceinline__ int strata_mc_dp4a(int a,int b,int c){
  unsigned int sum=(unsigned int)c;
  #pragma unroll
  for(int lane=0;lane<4;++lane) {
    int x=(int)(((unsigned int)a>>(8*lane))&255u);
    int y=(int)(((unsigned int)b>>(8*lane))&255u);
    sum+=(unsigned int)(((x^128)-128)*((y^128)-128));
  }
  return (int)sum;
}
#define __dp4a(a,b,c) strata_mc_dp4a((a),(b),(c))
