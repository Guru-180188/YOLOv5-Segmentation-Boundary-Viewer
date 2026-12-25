# YOLOv5 Segmentation Boundary Viewer

A small Python/YOLOv5 project that runs instance segmentation on a video or webcam and renders only red, 1-pixel outer boundaries for each detected object. Bounding boxes and labels are removed.

## Preview

![YOLOv5 segmentation boundary preview](assets/segmentation-preview.jpg)

[Watch the 8-second demo](assets/segmentation-demo.mp4)

## Features

- YOLOv5 instance segmentation for local video files and live webcam input
- Bounding boxes and labels disabled
- OpenCV morphology/contour extraction to reduce masks to their outer 1-pixel boundaries
- Red boundary overlay
- CUDA GPU support when available
- Live preview and saved inference output

## What it does

The segmentation predictor first gets YOLOv5's object masks, then for each mask:

1. Resizes the mask to the output frame.
2. Finds external contours with OpenCV.
3. Draws each contour at `thickness=1`.
4. Overlays the contour in red.

This is a boundary-only visualization; it does not remove pixels progressively from the mask center.

## Boundary reduction technique

The current implementation uses **external contour extraction**, rather than
eroding the mask inward from its center:

1. YOLOv5's predicted mask is resized to the output frame with nearest-neighbor
   interpolation.
2. `cv2.findContours(..., cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)` extracts
   the outer contour of each mask. `RETR_EXTERNAL` ignores internal holes, while
   `CHAIN_APPROX_NONE` preserves contour points without approximation.
3. `cv2.drawContours(..., thickness=1)` redraws only the contour onto an empty
   mask.

This is a compact and effective way to convert a filled segmentation mask into
a one-pixel outer boundary. It does not move from the center toward the
boundary; it traces the boundary already present in the segmentation result.
Bounding boxes and labels are disabled.

The alternative **morphological boundary** technique is mask minus erosion:

```python
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
eroded = cv2.erode(mask, kernel, iterations=1)
boundary = cv2.subtract(mask, eroded)
```

This produces a boundary from the difference between the mask and its inward
erosion. Contour extraction is used in the current project because it directly
draws clean external outlines. OpenCV uses BGR channel order, so
`(0, 0, 255)` is used for red.

## Repository layout

- `yolo_segm.py` - project wrapper and default webcam configuration
- `yolov5/segment/predict.py` - YOLOv5 segmentation predictor
- `assets/segmentation-preview.jpg` - README preview
- `assets/segmentation-demo.mp4` - short reference clip

## Requirements

- Linux with an available graphical display for `--view-img`
- Python 3.12
- NVIDIA GPU/CUDA or CPU
- Webcam device such as `/dev/video0` for live input

Install YOLOv5 and its dependencies in the project's Python environment:

```bash
git clone https://github.com/ultralytics/yolov5.git
cd yolov5
python -m pip install -r requirements.txt
cd ..
```

Apply the included predictor patch from the repository root so YOLOv5 emits
red 1-pixel boundaries instead of boxes and filled masks:

```bash
git -C yolov5 apply ../assets/yolov5-seg-boundary.patch
```

If `git -C yolov5 apply` cannot resolve the patch path, run:

```bash
cd yolov5
git apply ../assets/yolov5-seg-boundary.patch
cd ..
```

From the repository root, download or place `yolov5s-seg.pt` in the project root:

```bash
wget https://github.com/ultralytics/yolov5/releases/download/v7.0/yolov5s-seg.pt
```

The environment used for development is a virtual environment named `.venv`; activate it before running:

```bash
source .venv/bin/activate
```

## Run webcam

The default wrapper source is webcam `0`. It opens a live preview; press `q` with the preview window focused to quit.

```bash
python yolo_segm.py
```

If `/dev/video0` is unavailable or another camera is used, YOLOv5 source `0`, `1`, etc. selects the corresponding camera index:

```bash
python yolo_segm.py --source 1 --device 0 --view-img \
  --project runs --name segm_webcam --exist-ok
```

In a headless environment, YOLOv5 may disable on-screen display automatically.

## Run a video

```bash
python yolo_segm.py --source car_moving.mp4 --device 0 --view-img \
  --project runs --name segm_video --exist-ok
```

To process without opening a preview window:

```bash
python yolo_segm.py --source car_moving.mp4 --device 0 \
  --project runs --name segm_video --exist-ok
```

Saved results are written below `runs/<name>/`.

## Boundary customization

The boundary conversion is in `yolov5/segment/predict.py`. The masks are colored red in the mask plotting call:

```python
colors=[(0, 0, 255)] * len(boundary_masks)
```

OpenCV uses BGR channel order, so `(0, 0, 255)` is red. Change the tuple for another BGR color.

## Notes

- The YOLOv5 segmentation model detects objects and produces masks; this project does not train a custom model.
- Detection confidence and mask quality depend on scene, camera, lighting, model, and confidence thresholds.
- Webcam permissions may require membership in the `video` group or an OS-level camera permission.
- The reference demo was generated from `car_moving.mp4`.
