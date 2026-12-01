"""Shared NLI cross-encoder (DeBERTa-v3 MNLI) for entailment / contradiction checks."""
from __future__ import annotations

from functools import lru_cache

from src.utils import load_config


class NLI:
    def __init__(self, name: str, revision: str | None = None):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(name, revision=revision)
        self.model = AutoModelForSequenceClassification.from_pretrained(name, revision=revision).eval()
        self.device = "cpu"
        if torch.cuda.is_available() and torch.cuda.mem_get_info()[0] > 3 * 1024**3:
            self.device = "cuda"
            self.model = self.model.half()
        self.model.to(self.device)
        self.labels = {v.lower()[:7]: int(k) for k, v in self.model.config.id2label.items()}  # entailm/neutral/contrad
        self.name = name

    def probs(self, pairs: list[tuple[str, str]], label: str = "entailment", bs: int = 8) -> list[float]:
        """P(label | premise, hypothesis) for each pair; label in entailment/neutral/contradiction."""
        idx = self.labels[label[:7]]
        out: list[float] = []
        with self.torch.no_grad():
            for i in range(0, len(pairs), bs):
                prem, hyp = zip(*pairs[i : i + bs])
                enc = self.tok(list(prem), list(hyp), truncation=True, max_length=512, padding=True,
                               return_tensors="pt").to(self.device)
                p = self.torch.softmax(self.model(**enc).logits.float(), dim=-1)[:, idx]
                out += [round(float(x), 4) for x in p]
        return out


@lru_cache(maxsize=1)
def get_nli() -> NLI:
    cfg = load_config()["nli"]
    return NLI(cfg["model"], cfg.get("revision"))
