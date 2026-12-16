"""Probe the event API: vector size, batch limit, latency, optional fields. Prints no secrets."""

import os
import time

import httpx
import numpy as np
from dotenv import load_dotenv

load_dotenv()
BASE = os.environ["PARAM_API_BASE"].rstrip("/")
HEAD = {"Authorization": f"Bearer {os.environ['PARAM_API_KEY']}"}


def post(body: dict) -> httpx.Response:
    return httpx.post(f"{BASE}/embeddings", json=body, headers=HEAD, timeout=120)


def vecs(r: httpx.Response) -> np.ndarray:
    return np.asarray([d["embedding"] for d in r.json()["data"]], dtype=np.float32)


r = httpx.get(f"{BASE}/models", headers=HEAD, timeout=30)
print("models:", r.status_code, r.text[:300])

t = time.time()
r = post({"model": "param2-embedding", "input": ["What is the pension scheme for farmers?"]})
print("single:", r.status_code, f"{(time.time() - t) * 1000:.0f} ms")
if r.status_code != 200:
    print(r.text[:500])
    raise SystemExit(1)
j = r.json()
print("keys:", list(j.keys()), "usage:", j.get("usage"), "model:", j.get("model"))
v = vecs(r)
print("dim:", v.shape[1], "norm:", float(np.linalg.norm(v[0])))

for n in (16, 64, 128, 256):
    t = time.time()
    r = post({"model": "param2-embedding", "input": [f"sample text number {i} about paddy" for i in range(n)]})
    print(f"batch {n}:", r.status_code, f"{(time.time() - t) * 1000:.0f} ms", r.text[:120] if r.status_code != 200 else "")

for extra in ({"dimensions": 512}, {"instruction": "Retrieve text based on user query"}):
    r = post({"model": "param2-embedding", "input": ["धान में तना छेदक"], **extra})
    print("extra", extra, r.status_code, vecs(r).shape if r.status_code == 200 else r.text[:200])

pairs = ["मुझे क्रिकेट पसंद है", "I like cricket", "Stem borer control in paddy", "धान में तना छेदक का नियंत्रण", "PM Kisan beneficiary status"]
r = post({"model": "param2-embedding", "input": pairs})
m = vecs(r)
m /= np.linalg.norm(m, axis=1, keepdims=True)
print("cosine matrix:\n", np.round(m @ m.T, 3))
