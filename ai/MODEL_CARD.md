# Model card: effnetb0-5class (prototype)

Source of every figure: the team's "AI Module Evaluation" report and chart appendix. They were not reproduced by the robot code.

- **Model:** EfficientNet-B0 classifier, 224x224 RGB, ImageNet normalisation, exported to ONNX (logits).
- **Classes, in output order:** Broken-strands, Mechanical-Deformation, Deposit, Scratch, Spaced-strands.
- **Data:** 2236 single-target images: 1762 train, 316 validation, 158 test. Source: a Roboflow dataset [CHECK name and license].
- **Test (n = 158):** accuracy 0.9177, macro F1 0.8996, weighted F1 0.9175.
- **Time per frame:** about 5.2 ms on a PC GPU (RTX 4060). On the Pi 5: not measured.

## Limits
- There is no "normal" class. Every frame gets one of the 5 defect names. The only guard is the 0.70 threshold, and confidence is not calibrated.
- False alarms per run are not measured. Not tested with the robot camera or in the mock gallery.
- The classes describe stranded conductors. Cuts, burns and water on gallery cables are not covered.
- The test split has not been checked for leakage from training.
- The alert heatmap is an occlusion map (4x4 tiles). It is coarse and is not a defect outline.

A person checks every alert. This model makes no safety decision.
