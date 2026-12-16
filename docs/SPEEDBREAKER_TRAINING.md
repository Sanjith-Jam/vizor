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

Confidence 0.5 is an uncalibrated starting point. Running a second model adds compute cost; measure latency on the target Pi. Training results are exploratory and do not establish real riding reliability.
