# agent.py - 5 plugin core, da fix loi nhan dien tieng Viet
import hashlib, re, math, json, pathlib

class SmartAgent:
    def __init__(self):
        self.cache = {}

    def list_tools(self):
        return "\n".join([
            "- smart_guard: Kiem tra prompt truoc khi goi LLM",
            "- smart_cache: Cache ket qua LLM",
            "- smart_chunk: Chia van ban dai khong dut cau",
            "- smart_vector: Tim top_k cho RAG",
            "- smart_token: Uoc luong token tieng Viet + English",
        ])

    def call(self, name, args: dict):
        if name == "smart_chunk":
            return self._chunk(args.get("text",""), args.get("chunk_size", 2000), args.get("overlap", 200))
        if name == "smart_cache":
            return self._cache(args.get("prompt",""))
        if name == "smart_vector":
            return self._vector(args.get("query_vec",[]), args.get("docs_vec",[]), args.get("top_k", 3))
        if name == "smart_token":
            return self._token(args.get("text",""))
        if name == "smart_guard":
            return self._guard(args.get("prompt",""), args.get("max_tokens", 4000))
        raise ValueError(f"Khong co plugin {name}")

    def _chunk(self, text, chunk_size, overlap):
        chunks, pos = [], 0
        L = len(text)
        while pos < L:
            end = min(pos + chunk_size, L)
            if end < L:
                cut = -1
                for sep in [". ", "\n", ", ", " "]:
                    idx = text.rfind(sep, pos, end)
                    if idx > pos + chunk_size - 300:
                        cut = idx + len(sep)
                        break
                if cut > pos:
                    end = cut
            chunks.append(text[pos:end])
            pos = end
            if pos < L and overlap:
                pos = max(pos - overlap, 0)
                if len(chunks) > 1 and pos <= 0:
                    break
        tokens = sum(self._token(c)["tokens_est"] for c in chunks)
        return {"chunks": chunks, "count": len(chunks), "tokens_est": tokens}

    def _normalize(self, prompt):
        return re.sub(r"\s+", " ", prompt.strip().lower())

    def _cache(self, prompt):
        h = hashlib.sha256(self._normalize(prompt).encode("utf-8")).hexdigest()[:16]
        if h in self.cache:
            return {"hash": h, "hit": True, "cached_answer": self.cache[h]}
        return {"hash": h, "hit": False, "cached_answer": None}

    def cache_save(self, prompt, answer):
        h = hashlib.sha256(self._normalize(prompt).encode("utf-8")).hexdigest()[:16]
        self.cache[h] = answer

    def _vector(self, q, docs, top_k):
        def norm(v):
            n = math.sqrt(sum(x*x for x in v)) or 1
            return [x/n for x in v]
        qn = norm(q)
        scored = []
        for i, d in enumerate(docs):
            dn = norm(d)
            score = sum(a*b for a,b in zip(qn, dn))
            scored.append({"index": i, "score": round(float(score), 4)})
        scored.sort(key=lambda x: x["score"], reverse=True)
        return {"top_k": scored[:top_k]}

    def _token(self, text):
        chars = len(text)
        viet_marks = set("àáâãèéêìíòóôõùúýỳỵỷỹđăâêôơưÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝỲỴỶỸĐĂÂÊÔƠƯ")
        is_viet = any(ch in viet_marks for ch in text)
        words = len(text.split())
        tokens = int(words * 1.9 + chars * 0.05) if is_viet else int(words * 1.33 + chars * 0.02)
        return {"tokens_est": max(1, tokens), "chars": chars, "is_vietnamese": is_viet}

    def _guard(self, prompt, max_tokens):
        tokens = self._token(prompt)["tokens_est"]
        if tokens > max_tokens:
            ratio = max_tokens / max(1, tokens)
            keep = int(len(prompt) * ratio * 0.95)
            truncated = prompt[-keep:]
            dot = truncated.find(". ")
            if 0 < dot < 200:
                truncated = truncated[dot+2:]
            return {"ok": False, "reason": f"Vuot {tokens} > {max_tokens} token, da cat bot", "tokens_est": tokens, "truncated_prompt": truncated}
        if re.search(r"\b\d{9,12}\b|\b[\w.-]+@[\w.-]+\.\w+\b", prompt):
            return {"ok": True, "reason": "Canh bao: prompt co the chua email / CCCD", "tokens_est": tokens, "truncated_prompt": prompt}
        return {"ok": True, "reason": "OK", "tokens_est": tokens, "truncated_prompt": prompt}
