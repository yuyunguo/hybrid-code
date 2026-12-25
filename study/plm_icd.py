"""Published PLM-ICD classifier for MIMIC-IV ICD-10 (Edin et al, SIGIR 2023).

Run it only on charts from the published test split, or for development on its
validation split. It never saw MDACE's coding, so it is not used there.
"""
import hashlib
import json
import re

import torch
from torch import nn
from transformers import AutoConfig, AutoTokenizer, RobertaModel

from study.charts import Chart
from study.config import StudyConfig
from study.generate import Generation
from study.icd import normalize

FOLDER = StudyConfig().data_dir / "external" / "plm"
CHECKPOINT = FOLDER / "files/model_checkpoints/mimiciv_icd10/plm-icd/final_model.pt"
ENCODER = FOLDER / "RoBERTa-base-PM-M3-Voc/RoBERTa-base-PM-M3-Voc-hf"
MAX_WORDS = 4_000
CHUNK = 128
_DIAGNOSIS = re.compile(r"[A-Z]\d[0-9A-Z](\.[0-9A-Z]{1,4})?")


def prepare(text: str) -> str:
    """Clean text exactly as the published pipeline does, then cut to 4,000 words."""
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    text = re.sub(r"(\s\d+)+\s", " ", text)
    return " ".join(text.split()[:MAX_WORDS])


def to_diagnosis_codes(codes: list[str]) -> list[str]:
    """Drop procedure codes and normalize the rest."""
    return [normalize(code) for code in codes if _DIAGNOSIS.fullmatch(code)]


class _LabelAttention(nn.Module):
    """Label-wise attention from the published model."""

    def __init__(self, size: int, labels: int) -> None:
        super().__init__()
        self.first_linear = nn.Linear(size, size, bias=False)
        self.second_linear = nn.Linear(size, labels, bias=False)
        self.third_linear = nn.Linear(size, labels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        weights = self.second_linear(torch.tanh(self.first_linear(x)))
        pooled = torch.softmax(weights, dim=1).transpose(1, 2) @ x
        return (self.third_linear.weight * pooled).sum(dim=2) + self.third_linear.bias


class PlmIcd:
    """Published weights with their published decision threshold."""

    def __init__(self) -> None:
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        saved = torch.load(CHECKPOINT, map_location="cpu", weights_only=True)
        labels = json.loads((CHECKPOINT.parent / "target2index.json").read_text())
        self.labels = sorted(labels, key=lambda code: labels[code])
        self.threshold = float(saved["db"])
        config = AutoConfig.from_pretrained(ENCODER)
        self.encoder = RobertaModel(config, add_pooling_layer=False)
        self.attention = _LabelAttention(config.hidden_size, len(self.labels))
        for module, prefix in ((self.encoder, "roberta."), (self.attention, "attention.")):
            state = {k[len(prefix):]: v for k, v in saved["model"].items() if k.startswith(prefix)}
            result = module.load_state_dict(state, strict=False)
            if result.missing_keys:
                raise ValueError(f"Checkpoint lacks {len(result.missing_keys)} weights")
            nn.Module.to(module, self.device).eval()
        self.tokenizer = AutoTokenizer.from_pretrained(ENCODER, do_lower_case=True)
        self.digest = hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()

    @torch.inference_mode()
    def generate(self, chart: Chart) -> Generation:
        """Return diagnosis codes scored above the published threshold."""
        ids = self.tokenizer(prepare(chart.text), verbose=False)["input_ids"]
        padding = -len(ids) % CHUNK
        tokens = torch.tensor(ids + [self.tokenizer.pad_token_id] * padding).view(-1, CHUNK)
        # The published code pads this mask with 1, so padding is attended to as well.
        mask = torch.ones_like(tokens)
        hidden = self.encoder(tokens.to(self.device), attention_mask=mask.to(self.device))[0]
        scores = torch.sigmoid(self.attention(hidden.reshape(1, -1, hidden.shape[-1])))[0].cpu()
        chosen = [self.labels[i] for i in torch.nonzero(scores > self.threshold).flatten()]
        words = len(re.sub(r"[^a-z0-9]+", " ", chart.text.lower()).split())
        return Generation(
            to_diagnosis_codes(chosen), "ok", words > MAX_WORDS, self.digest,
            prompt_tokens=len(ids),
        )
