"""ONNX Runtime detector driven by model/config.json (design 4.7). CPU only, no torch.

Two kinds of model. With "classes" in config.json: a classifier that returns logits (score = top softmax
probability). Without it: a model that returns an anomaly map (score = map maximum * score_scale).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pi.ai.detectors.base import Detector

GRID = 6  # occlusion heatmap: GRID x GRID extra runs, only when an alert fires
KEEP = 0.5  # tiles with at least this share of the biggest drop make the box [EST, tune on real pictures]
KEYS = ("name", "input_size", "mean", "std", "roi", "threshold", "score_scale")


def _weights(n_in: int, n_out: int) -> np.ndarray:
    """Antialiased bilinear resize matrix, the same filter as PIL (used by torchvision in training)."""
    scale = n_in / n_out
    centers = (np.arange(n_out) + 0.5) * scale
    dist = np.abs(np.arange(n_in) + 0.5 - centers[:, None]) / max(scale, 1.0)
    w = np.clip(1.0 - dist, 0.0, None)
    return (w / w.sum(axis=1, keepdims=True)).astype(np.float32)


def resize(img: np.ndarray, w: int, h: int) -> np.ndarray:
    """HxWx3 uint8 to h x w x 3 float32 (0..255)."""
    wx, wy = _weights(img.shape[1], w).T, _weights(img.shape[0], h)
    src = img.astype(np.float32)
    return np.stack([np.rint(wy @ np.rint(src[:, :, c] @ wx)) for c in range(3)], axis=2)


class OnnxDetector(Detector):
    name = "onnx"

    def __init__(self, threads: int = 2):
        self.threads = threads

    def load(self, model_dir: str) -> None:
        import onnxruntime as ort  # imported here so the dummy runs without it

        folder = Path(model_dir)
        cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        missing = [k for k in KEYS if k not in cfg]
        if missing:
            raise ValueError(f"config.json: missing {', '.join(missing)}")
        if cfg.get("bank_file"):
            raise ValueError("config.json: bank_file (separate memory bank) is not supported")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads, opts.inter_op_num_threads = self.threads, 1
        self.session = ort.InferenceSession(str(folder / "model.onnx"), opts, providers=["CPUExecutionProvider"])
        self.input = self.session.get_inputs()[0].name
        self.size = tuple(int(v) for v in cfg["input_size"])
        self.mean = np.array(cfg["mean"], np.float32)
        self.std = np.array(cfg["std"], np.float32)
        self.roi = tuple(int(v) for v in cfg["roi"])
        self.threshold, self.scale = float(cfg["threshold"]), float(cfg["score_scale"])
        self.classes = list(cfg.get("classes") or [])
        self.name, self._top = str(cfg["name"]), 0
        out = self._run(self._tensor(np.zeros((self.size[1], self.size[0], 3), np.uint8)))
        if self.classes and out.size != len(self.classes):
            raise ValueError(f"model has {out.size} outputs, config.json lists {len(self.classes)} classes")

    def _crop(self, frame: np.ndarray) -> tuple[np.ndarray, tuple[int, int, int, int]]:
        x, y, w, h = self.roi
        x, y = max(0, min(x, frame.shape[1] - 1)), max(0, min(y, frame.shape[0] - 1))
        part = frame[y:y + h, x:x + w]
        return part, (x, y, part.shape[1], part.shape[0])

    def _tensor(self, part: np.ndarray) -> np.ndarray:
        rgb = resize(part, *self.size)[:, :, ::-1] / 255.0
        return ((rgb - self.mean) / self.std).transpose(2, 0, 1)[None].astype(np.float32)

    def _run(self, x: np.ndarray) -> np.ndarray:
        return np.asarray(self.session.run(None, {self.input: x})[0], np.float32)

    def _probs(self, x: np.ndarray) -> np.ndarray:
        logits = self._run(x).reshape(-1).astype(np.float64)
        e = np.exp(logits - logits.max())
        return e / e.sum()

    def score(self, frame_bgr: np.ndarray) -> tuple[float, np.ndarray]:
        import cv2

        part, (x, y, w, h) = self._crop(frame_bgr)
        heat = np.zeros(frame_bgr.shape[:2], np.float32)
        if self.classes:
            probs = self._probs(self._tensor(part))
            self._top = int(probs.argmax())
            self.last_class = self.classes[self._top]
            return float(probs[self._top]), heat
        amap = np.squeeze(self._run(self._tensor(part))).astype(np.float32)
        if amap.ndim != 2:
            raise ValueError(f"anomaly map must be 2-D, got shape {amap.shape}")
        value = max(float(amap.max()) * self.scale, 0.0)
        heat[y:y + h, x:x + w] = cv2.resize(np.clip(amap * self.scale, 0.0, 1.0), (w, h))
        return value, heat

    def explain(self, frame_bgr: np.ndarray, heat: np.ndarray) -> np.ndarray:
        """Classifier only: hide one tile at a time and map how much the top probability drops."""
        if not self.classes:
            return heat
        import cv2

        part, (x, y, w, h) = self._crop(frame_bgr)
        full = self._tensor(part)
        base = self._probs(full)
        top = int(base.argmax())
        self.last_box = None

        def odds(p: np.ndarray) -> float:  # log-odds still moves when the probability is near 1
            q = float(np.clip(p[top], 1e-12, 1 - 1e-12))
            return float(np.log(q / (1 - q)))
        drop = np.zeros((GRID, GRID), np.float32)
        ys = np.linspace(0, full.shape[2], GRID + 1).astype(int)
        xs = np.linspace(0, full.shape[3], GRID + 1).astype(int)
        for i in range(GRID):
            for j in range(GRID):
                hidden = full.copy()
                hidden[:, :, ys[i]:ys[i + 1], xs[j]:xs[j + 1]] = 0.0  # 0 = the mean colour
                drop[i, j] = max(odds(base) - odds(self._probs(hidden)), 0.0)
        out = np.zeros(frame_bgr.shape[:2], np.float32)
        if drop.max() > 0:
            out[y:y + h, x:x + w] = cv2.resize(drop / drop.max(), (w, h))
            # box: the group of strong tiles that holds the strongest one, as fractions of the whole frame
            _, groups = cv2.connectedComponents((drop >= KEEP * drop.max()).astype(np.uint8))
            rows, cols = np.nonzero(groups == groups[np.unravel_index(drop.argmax(), drop.shape)])
            fh, fw = frame_bgr.shape[:2]
            left, right = x + cols.min() * w / GRID, x + (cols.max() + 1) * w / GRID
            top_y, bottom = y + rows.min() * h / GRID, y + (rows.max() + 1) * h / GRID
            self.last_box = [round(float(v), 4) for v in (left / fw, top_y / fh, (right - left) / fw, (bottom - top_y) / fh)]
        return np.clip(out, 0.0, 1.0)
