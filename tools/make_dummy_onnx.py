"""Writes a tiny fake anomaly model folder to test the ONNX loader. It detects nothing.

Needs the `onnx` package (PC only): pip install onnx
Run: python tools/make_dummy_onnx.py --out model_dummy
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SIZE = 64


def build(out: Path) -> Path:
    """model.onnx returns the mean absolute value of the input per pixel, shape 1x1xHxW."""
    from onnx import TensorProto, helper, save

    shape = [1, 3, SIZE, SIZE]
    graph = helper.make_graph(
        [helper.make_node("Abs", ["x"], ["a"]),
         helper.make_node("ReduceMean", ["a"], ["map"], axes=[1], keepdims=1)],
        "dummy", [helper.make_tensor_value_info("x", TensorProto.FLOAT, shape)],
        [helper.make_tensor_value_info("map", TensorProto.FLOAT, [1, 1, SIZE, SIZE])])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)], ir_version=8)
    out.mkdir(parents=True, exist_ok=True)
    save(model, str(out / "model.onnx"))
    cfg = {"name": "dummy-onnx", "input_size": [SIZE, SIZE], "mean": [0, 0, 0], "std": [1, 1, 1],
           "roi": [0, 0, 1280, 720], "threshold": 0.5, "score_scale": 1.0, "backbone": "none",
           "bank_file": None, "anomalib_version": None}
    (out / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Fake ONNX model folder for tests")
    ap.add_argument("--out", default="model_dummy")
    print(build(Path(ap.parse_args().out)))
