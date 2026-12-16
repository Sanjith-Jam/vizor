# Segmentation training references

This guide records the two supplied Kaggle notebooks and adds a local training entry point for pothole instance segmentation.

## Pothole instance segmentation

- Notebook: [Pothole Segmentation for Road Damage Assessment](https://www.kaggle.com/code/farzadnekouei/pothole-segmentation-for-road-damage-assessment)
- Dataset: [Pothole Image Segmentation Dataset](https://www.kaggle.com/datasets/farzadnekouei/pothole-image-segmentation-dataset)
- The notebook describes 720 training and 60 validation images at 640×640, formatted as one-class Ultralytics YOLO segmentation data. It cites CC BY 4.0 for the Roboflow export; check the current dataset card and attribution terms before redistributing downloaded images.
- Notebook license: Apache-2.0.

Install the vision dependencies and train from a local dataset YAML:

```bash
python -m pip install -r vision-ai/requirements.txt
python vision-ai/train_segmentation.py --data /path/to/Pothole_Segmentation_YOLOv8/data.yaml --device 0
```

Use --device cpu for CPU training. Reduce --batch or --imgsz if memory is limited. Results are written under output/segmentation/pothole-yolov8n-seg/ by default; the best checkpoint is normally weights/best.pt.

The YAML should point to image directories for train and val. Corresponding label files must contain a class index followed by normalized polygon coordinates.

## Road semantic segmentation / U-Net

- Notebook: [Roads Segmentation RGB Mask UNET](https://www.kaggle.com/code/stpeteishii/roads-segmentation-rgb-mask-unet)
- This notebook uses a separate road-scene dataset with RGB images and RGB masks resized to 512×512, then builds a TensorFlow/Keras U-Net.
- Notebook license: Apache-2.0. Verify the current license and attribution for the input dataset before downloading or redistributing it.

This is road-surface semantic segmentation, not pothole instance segmentation. Keep its masks in a separate task; they cannot be merged into pothole polygon labels without relabeling. The notebook's run loads only a small subset and its RGB-mask output/loss setup should be reviewed before relying on its reported metrics.

## Runtime integration

The existing vision-ai/train.py and Banana Pi inference path train and consume object-detection outputs. This new script trains instance masks. Its checkpoint does not directly replace the detector or edge runner. A segmentation-aware inference adapter and output contract are needed before deployment.

## Example dataset YAML

```yaml
path: /absolute/path/to/dataset
train: images/train
val: images/valid
names:
  0: pothole
```
