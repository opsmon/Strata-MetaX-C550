"""Repeat the local, short-prompt C550 benchmark. No prompt or credentials in output."""
import argparse
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from threading import Barrier
from time import monotonic, sleep
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def stream(barrier):
    client = build_opener(ProxyHandler({}), LocalOnly())
    req = Request(url, payload, {"Content-Type": "application/json", "Authorization": "Bearer " + key})
    first = None
    usage = {}
    digest = hashlib.sha256()
    barrier.wait(timeout=10)
    start = monotonic()
    with client.open(req, timeout=100) as response:
        for line in response:
            if not line.startswith(b"data: {"):
                continue
            event = json.loads(line[6:])
            if event.get("usage"):
                usage = event["usage"]
            if event.get("choices"):
                delta = event["choices"][0]["delta"].get("content") or ""
                if delta and first is None:
                    first = monotonic()
                digest.update(delta.encode())
    end = monotonic()
    if first is None or usage.get("completion_tokens") != 256 or usage.get("prompt_tokens") != 63:
        raise RuntimeError("Expected 63 prompt tokens and 256 generated tokens")
    return start, first, end, digest.hexdigest()[:12]


parser = argparse.ArgumentParser()
parser.add_argument("clients", type=int, nargs="+", choices=[1, 2, 4])
args = parser.parse_args()
key = Path(os.environ["KEYFILE"]).read_text().strip()
url = f"http://127.0.0.1:{int(os.environ.get('PORT', '18081'))}/v1/chat/completions"
prompt = "Объясни программисту на русском языке, как работает кеширование префиксов в языковых моделях. Напиши подробную статью с тремя примерами и разбором ограничений."
payload = json.dumps(dict(model="qwen4", messages=[dict(role="user", content=prompt)],
                          max_tokens=256, temperature=0, seed=42, stream=True,
                          stream_options={"include_usage": True},
                          chat_template_kwargs={"enable_thinking": False, "reasoning_effort": "off"})).encode()
print("clients rep aggregate_tps client_decode_tps elapsed_s last_first_text_s output_hashes")
for n in args.clients:
    rows = []
    for rep in range(4):
        barrier = Barrier(n)
        with ThreadPoolExecutor(n) as pool:
            batch = list(pool.map(stream, [barrier] * n))
        elapsed = max(x[2] for x in batch) - min(x[0] for x in batch)
        decode = [round(255 / (end - first), 3) for _, first, end, _ in batch]
        latest = max(first - start for start, first, _, _ in batch)
        row = [round(256 * n / elapsed, 3), round(median(decode), 4), round(elapsed, 3), round(latest, 3)]
        print(n, rep, *row, *(x[3] for x in batch), flush=True)
        if rep:
            rows.append(row)
        sleep(1)
    print(n, "median", *map(median, zip(*rows)), flush=True)
