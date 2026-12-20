ARG BASE=cr.metax-tech.com/public-ai-release/maca/vllm-metax@sha256:d4a480adb33ceb5bb7b4c67f0652724df51cc5eae8847456a7adc443f976f55b
FROM ${BASE}
LABEL org.opencontainers.image.title="Strata C550 Q4S" org.opencontainers.image.version="0.1.84-2slot" org.opencontainers.image.revision="eb6613fa60b2cf8ce565bd240950988ff67baf22"
COPY root/ /test/
COPY LICENSE STRATA-LICENSE GGML-LICENSE NOTICE.md /test/
WORKDIR /test
ENV HOME=/home/strata
ENTRYPOINT ["/bin/bash","/test/serve100/resident.sh"]
CMD []
