"""The five SMART plugins: guard, cache, chunk, vector and token.

All plugins are dependency-free and work offline.
"""

from __future__ import annotations

import hashlib
import math
import re
from collections import OrderedDict
from typing import Any

VIETNAMESE_MARKS = set(
    "àáâãèéêìíòóôõùúýỳỵỷỹđăâêôơư"
    "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝỲỴỶỸĐĂÂÊÔƠƯ"
)

TOOL_DESCRIPTIONS = [
    "- smart_guard: Kiem tra prompt truoc khi goi LLM",
    "- smart_cache: Cache ket qua LLM",
    "- smart_chunk: Chia van ban dai khong dut cau",
    "- smart_vector: Tim top_k cho RAG",
    "- smart_token: Uoc luong token tieng Viet + English",
]


class SmartAgent:
    """Small, deterministic toolkit used by the CLI and the MCP server."""

    CACHE_LIMIT = 1000
    CHUNK_LOOKBACK = 300

    def __init__(self) -> None:
        self.cache: OrderedDict[str, Any] = OrderedDict()

    def list_tools(self) -> str:
        return "\n".join(TOOL_DESCRIPTIONS)

    def call(self, name: str, args: dict) -> dict:
        handlers = {
            "smart_chunk": lambda: self._chunk(
                args.get("text", ""), args.get("chunk_size", 2000), args.get("overlap", 200)
            ),
            "smart_cache": lambda: self._cache(args.get("prompt", "")),
            "smart_vector": lambda: self._vector(
                args.get("query_vec", []), args.get("docs_vec", []), args.get("top_k", 3)
            ),
            "smart_token": lambda: self._token(args.get("text", "")),
            "smart_guard": lambda: self._guard(args.get("prompt", ""), args.get("max_tokens", 4000)),
        }
        try:
            handler = handlers[name]
        except KeyError:
            raise ValueError(f"Khong co plugin {name}") from None
        return handler()

    # -- chunk -------------------------------------------------------------
    def _chunk(self, text: str, chunk_size: int, overlap: int) -> dict:
        chunk_size = max(1, int(chunk_size))
        overlap = max(0, min(int(overlap), chunk_size - 1))

        chunks: list[str] = []
        length = len(text)
        pos = 0

        while pos < length:
            hard_end = min(pos + chunk_size, length)
            end = hard_end

            if hard_end < length:
                window_start = max(pos, hard_end - self.CHUNK_LOOKBACK)
                for separator in (". ", "\n", ", ", " "):
                    index = text.rfind(separator, window_start, hard_end)
                    if index != -1:
                        end = index + len(separator)
                        break

            if end <= pos:  # defensive: always make progress
                end = hard_end

            chunks.append(text[pos:end])
            if end >= length:
                break

            next_pos = end - overlap
            pos = next_pos if next_pos > pos else end

        tokens = sum(self._token(chunk)["tokens_est"] for chunk in chunks)
        return {"chunks": chunks, "count": len(chunks), "tokens_est": tokens}

    # -- cache -------------------------------------------------------------
    @staticmethod
    def _normalize(prompt: str) -> str:
        return re.sub(r"\s+", " ", prompt.strip().lower())

    @classmethod
    def _hash_prompt(cls, prompt: str) -> str:
        return hashlib.sha256(cls._normalize(prompt).encode("utf-8")).hexdigest()[:16]

    def _cache(self, prompt: str) -> dict:
        digest = self._hash_prompt(prompt)
        if digest in self.cache:
            self.cache.move_to_end(digest)
            return {"hash": digest, "hit": True, "cached_answer": self.cache[digest]}
        return {"hash": digest, "hit": False, "cached_answer": None}

    def cache_save(self, prompt: str, answer: Any) -> None:
        digest = self._hash_prompt(prompt)
        self.cache[digest] = answer
        self.cache.move_to_end(digest)
        while len(self.cache) > self.CACHE_LIMIT:
            self.cache.popitem(last=False)

    # -- vector ------------------------------------------------------------
    @staticmethod
    def _normalize_vector(vector: list[float]) -> list[float]:
        magnitude = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / magnitude for value in vector]

    def _vector(self, query: list[float], documents: list[list[float]], top_k: int) -> dict:
        query_norm = self._normalize_vector(query)
        scored = []
        for index, document in enumerate(documents):
            document_norm = self._normalize_vector(document)
            score = sum(a * b for a, b in zip(query_norm, document_norm))
            scored.append({"index": index, "score": round(float(score), 4)})

        scored.sort(key=lambda item: item["score"], reverse=True)
        return {"top_k": scored[: max(0, int(top_k))]}

    # -- token -------------------------------------------------------------
    def _token(self, text: str) -> dict:
        chars = len(text)
        is_vietnamese = any(char in VIETNAMESE_MARKS for char in text)
        words = len(text.split())
        if is_vietnamese:
            tokens = int(words * 1.9 + chars * 0.05)
        else:
            tokens = int(words * 1.33 + chars * 0.02)
        return {"tokens_est": max(1, tokens), "chars": chars, "is_vietnamese": is_vietnamese}

    # -- guard -------------------------------------------------------------
    def _guard(self, prompt: str, max_tokens: int) -> dict:
        tokens = self._token(prompt)["tokens_est"]
        max_tokens = max(1, int(max_tokens))

        if tokens > max_tokens:
            keep = int(len(prompt) * (max_tokens / tokens) * 0.95)
            truncated = prompt[:keep]
            last_sentence = truncated.rfind(". ")
            if last_sentence > 0:
                truncated = truncated[: last_sentence + 2]
            return {
                "ok": False,
                "reason": f"Vuot {tokens} > {max_tokens} token, da cat bot",
                "tokens_est": tokens,
                "truncated_prompt": truncated,
            }

        if re.search(r"\b\d{9,12}\b|\b[\w.-]+@[\w.-]+\.\w+\b", prompt):
            return {
                "ok": True,
                "reason": "Canh bao: prompt co the chua email / CCCD",
                "tokens_est": tokens,
                "truncated_prompt": prompt,
            }

        return {"ok": True, "reason": "OK", "tokens_est": tokens, "truncated_prompt": prompt}
