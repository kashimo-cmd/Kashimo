# AI

**Status: plug-in built (K11), tested on a PC only. The prototype model is selectable, not validated for the robot. `ai.detector` stays `dummy` by default.**

## How it fits
- Runtime code: `pi/ai/`. Contract: [design.md](../docs/design.md) 4.7 and 6.4.
- Model: 5-class EfficientNet-B0 classifier. Figures and limits: [MODEL_CARD.md](MODEL_CARD.md).
- Model files go in `model/` and are **not in Git**.

## Install the model
| Source file | Name in `model/` |
|---|---|
| `best_model.onnx` | `model.onnx` |
| `best_model_onnx.data` or `best_model.onnx.data` | `best_model.onnx.data` (exactly this name) |
| `ai/config.json` | `config.json` |

Check: `python -m pi.ai.worker --detector onnx --image blank`. To use it, set `ai.detector: onnx` in `config/config.yaml` and restart the AI service.

## What belongs in this folder
| File | Purpose |
|---|---|
| `DATA_COLLECTION.md` | Rules for photographing staged defects (the Data Collection Guide) |
| `MODEL_CARD.md` | Version, data, classes, metrics, limits |
| `config.json` | Settings of the model, copied into `model/` |
| `eval/` | Holdout and false-alarm results per model version (small CSV or Markdown) |
Add the missing ones when they exist. Do not commit datasets or weights.

## Rules
- Distinguish implemented from planned. Do not claim a detection rate without an `eval/` file.
- Staged defects on dead cables only. Never collect data near live power.
- Collect data with the final camera, LED and height.
