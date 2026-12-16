# Speed breaker training and warnings

The [starter dataset](../vision-ai/datasets/speedbreakers/README.md) includes the 8 supplied images and 36 additional attributed images. It includes provisional box labels, explicit scene splits and excluded examples. A separate one-class speed breaker detector preserves the existing pothole checkpoint and its class mapping.

## Train

Use a Python environment with Ultralytics 8.3.228 and compatible PyTorch/Torchvision installed:

```sh
python vision-ai/train_speedbreakers.py --epochs 100 --device 0 --imgsz 320
# CPU exploratory run:
python vision-ai/train_speedbreakers.py --epochs 30 --device cpu --freeze 10
```

Generated weights, metrics and the resolved YAML are written to `output/speedbreakers/`, which is ignored by Git. The script uses the supplied train/validation lists instead of reshuffling adjacent frames. Review labels and add varied scenes before longer training. Speed breakers currently use bounding boxes; no speed breaker segmentation masks are provided.

## Prediction alert

```sh
python vision-ai/bpi_inference.py --speedbreaker-model output/speedbreakers/speedbreaker/weights/best.pt --speedbreaker-conf 0.5 --speak-alerts --serial-port /dev/ttyUSB0 --headless
```

The existing `--model` continues to identify potholes; `--speedbreaker-model` adds a second detector. A checkpoint containing both recognized classes can instead be passed with `--model`. The runtime recognizes `speed_breaker`, `speed bump`, `speed-bump` and related names. Crack and pothole classes do not count as speed breakers.

Lane and bounding-box area filters apply to both detectors. Speed breaker warnings require the configured repeated-hit consensus (default 3 of 5 frames), with a five-second warning cooldown. Accepted detections print **“Alert: speed breaker ahead”**, write a distinct `SPEED_BREAKER` HUD event when `--events-out` is used, and send `SPEED_BREAKER_ALERT:CENTER` to the ESP32. These events are not submitted to the pothole observation database.

The updated ESP32 firmware displays **“ALERT: SPEED BREAKER / AHEAD”** while retaining the navigation arrow and distance. Flash the firmware update to enable this message. `--speak-alerts` also speaks the exact phrase if `espeak-ng` or `espeak` is installed on the Pi and an audio output is connected. Camera warnings use no invented distance estimate. The Android app's existing map warnings are a separate path; this change targets the camera-to-helmet UART path.

Confidence 0.5 is an uncalibrated starting point. If `--speedbreaker-conf` is omitted, a sibling `model_metadata.json` supplies the validation-selected value; otherwise the fallback is 0.5. Keep the metadata beside the checkpoint. Use the same `--imgsz 320` as the calibration run. Running a second model adds compute cost; measure latency on the target Pi.

## Actual training result — 16 December 2026

An initial 30-epoch CPU run froze the backbone. A second run started from that checkpoint with all layers trainable and a maximum of 100 epochs; early stopping ended it at 39 epochs. The final checkpoint's validation mAP@50 is 0.357 on seven provisional boxes from one road scene.

```sh
python vision-ai/evaluate_speedbreakers.py --model output/speedbreakers/speedbreaker/weights/best.pt --imgsz 320
```

The evaluator uses one-to-one IoU >= 0.5 matching, selects confidence using validation F1, then evaluates the separate test image once. Its selected threshold was 0.05: validation TP/FP/FN = 3/11/4 (21.4% precision, 42.9% recall). The single test image had TP/FP/FN = 1/2/0. This model has too many false positives for dependable riding alerts. The threshold is a diagnostic result, not a deployment recommendation.

The measured results, checkpoint SHA-256 and full confidence sweep are in [SPEEDBREAKER_RESULTS.json](SPEEDBREAKER_RESULTS.json). The generated checkpoint is supplied separately as a local output; model binaries are excluded from this repository by its existing asset policy. Source Ultralytics weights/framework retain AGPL-3.0 terms. More reviewed labels, varied capture locations and hard negative examples are needed before deployment.

Checks passed: Python syntax, 10 existing edge-inference tests, 3 cloud/outbox tests, and 2 new class-filter/consensus/cooldown tests. Dataset boxes were checked for valid normalized bounds. The firmware build could not complete because PlatformIO requires write access to its external package lock; firmware has not been flashed or verified on hardware. Spoken output also requires a real audio device and espeak installation.
