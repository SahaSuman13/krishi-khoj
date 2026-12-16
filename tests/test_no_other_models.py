"""Guard the event rule: Param 2 Embedding is the only model the product may use."""

import re
from pathlib import Path

BANNED = [
    "transformers", "sentence_transformers", "openai", "anthropic", "cohere",
    "google.generativeai", "google.genai", "torch", "onnxruntime", "langdetect",
    "langid", "fasttext", "spacy", "stanza", "polyglot", "ollama", "llama_cpp",
    "vllm", "tensorflow", "keras", "jax", "gensim",
]
PRODUCT_DIRS = ["src", "app", "scripts"]
IMPORT = re.compile(r"^\s*(?:from|import)\s+([\w.]+)", re.MULTILINE)


def test_no_banned_imports():
    root = Path(__file__).resolve().parents[1]
    for d in PRODUCT_DIRS:
        for f in (root / d).rglob("*.py"):
            for mod in IMPORT.findall(f.read_text(encoding="utf-8")):
                top = mod.split(".")[0]
                assert mod not in BANNED and top not in BANNED, f"{f}: imports {mod}"


def test_only_embed_module_calls_the_api():
    root = Path(__file__).resolve().parents[1]
    for d in ["src", "app"]:
        for f in (root / d).rglob("*.py"):
            text = f.read_text(encoding="utf-8")
            if "/embeddings" in text:
                assert f.name == "embed.py", f"{f} calls the embeddings endpoint directly"
