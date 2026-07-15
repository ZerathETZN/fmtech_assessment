# Task 2 – Vehicle Counter

Detect and count vehicles passing through a point in a traffic video, using
computer vision.

---

## Approach

The pipeline has three stages: **detect → track → count**.

1. Detection - YOLOv8n (COCO-pretrained) operates on each frame and provides output of detections.
   Predicts bounding boxes, class IDs and confidence scores for all of it.
   recognizes. Only cars are included in the detection (vehicle classes, car).
   Motorcycle, bus, truck were omitted due to thresholding (confidence ≥ 0.3),
   Even if it reaches the tracker, it flickers before it gets there in a state of low confidence.


2. Tracking — YOLO alone re-detects independently each frame without any
   The unique ability to recall stuff between frames, which on its own is not capable of recalling "the same van as three
   From a "new van" "frames ago." ByteTrack links per-frame detections into
   persistent tracks. Each vehicle has a unique ID that is retained across frames.
   Without it, one vehicle crossing would be all but impossible.
   The line would look like several independent, uncounted detections.

3. **Counting** — A virtual line is drawn down the middle of the frame,
   oriented **vertically**. This is important because this camera is used to shoot the road laterally,
   vehicles travel in a horizontal direction over the frame instead of
   toward/away from the camera, which means that a vertical line is actually.
   perpendicular to the direction of travel — a horizontal line would never be crossed by the line.
   footage at all.

   Crossings are counted using custom logic, not using the traditional method.
   Once a bounding box is created for a vehicle using `sv.LineZone`, its built-in in/out counters:
   Jitter some of the pixels up and down, across the line (partial occlusion)
   The library records each of these (from the guardrail, detection noise),
   of those flares as its own crossing, which double or triple counts
   one true car. This repair was applied here to limit the number of crossings.
   per tracker ID, ever: any time a track is counted, additional jitter
   The same ID will be ignored from that same name.

4. Annotation — Bounding boxes, tracker ID, class label, confidence
   score, the counting line, and a running total are burned into the output
   video frame by frame.


---

## Technologies and Tools

- **Python 3.10**
- **YOLOv8n** (Ultralytics) — object detection
- **ByteTrack** (via `supervision`) — multi-object tracking
- **Supervision** — detection/tracking utilities, line-zone geometry, and
  frame annotation
- **OpenCV** — video I/O and text overlay
- **NumPy** — vectorized class-ID filtering (pinned `<2.0.0`; `supervision`'s
  line-crossing math is not yet compatible with NumPy 2.x's removal of 2D
  vector support in `np.cross`)

---

## Steps to Reproduce

1. **Create and activate a virtual environment** (recommended — avoids
   conflicts with other Python installs on the machine):
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add the input video.** Place the traffic video inside `input/` and
   name it `traffic.mp4`.

4. **Run:**
   ```bash
   python car_counter.py
   ```
   `yolov8n.pt` is downloaded automatically on first run. `output/` is
   created automatically if it doesn't already exist.

5. **Check the result.** The annotated video is written to
   `output/car_counter_output.mp4`, and a final vehicle count is printed to
   the console:
   ```
   --------------------------------
   Vehicle Counting Finished
   Total Vehicles = 5
   --------------------------------
   ```