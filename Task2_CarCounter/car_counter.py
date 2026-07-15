import os
from ultralytics import YOLO
import supervision as sv
import cv2
import numpy as np

# -----------------------
# Configuration
# -----------------------

VIDEO_PATH = "input/traffic.mp4"
OUTPUT_PATH = "output/car_counter_output.mp4"
CONFIDENCE_THRESHOLD = 0.3  # filters low-confidence flicker detections before tracking


VEHICLE_CLASSES = [2, 3, 5, 7]


os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)



model = YOLO("yolov8n.pt")


video_info = sv.VideoInfo.from_video_path(VIDEO_PATH)


line_start = sv.Point(video_info.width // 2, 0)
line_end = sv.Point(video_info.width // 2, video_info.height)

line_zone = sv.LineZone(
    start=line_start,
    end=line_end,
    triggering_anchors=(sv.Position.BOTTOM_CENTER,)
)

# sv.LineZone re-counts every time a jittery box flickers across the line
# (e.g. from partial occlusion), which double/triple-counts a single vehicle
# that wobbles near x=960. We track crossings ourselves instead, capped at
# one count per tracker ID for the life of that track, regardless of how many
# times its anchor flickers back and forth once it has crossed.
line_x = video_info.width // 2
track_last_side = {}
counted_ids = set()
total_count = 0

line_annotator = sv.LineZoneAnnotator(
    thickness=4,
    text_thickness=2,
    text_scale=1
)

box_annotator = sv.BoxAnnotator(
    thickness=2
)

label_annotator = sv.LabelAnnotator()

tracker = sv.ByteTrack()

# -----------------------
# Video Writer
# -----------------------

sink = sv.VideoSink(
    OUTPUT_PATH,
    video_info
)

# -----------------------
# Processing
# -----------------------

with sink:

    for frame in sv.get_video_frames_generator(VIDEO_PATH):

        results = model(frame, conf=CONFIDENCE_THRESHOLD, verbose=False)[0]

        detections = sv.Detections.from_ultralytics(results)

        # Keep only vehicles
        detections = detections[
            np.isin(
                detections.class_id,
                VEHICLE_CLASSES
            )
        ]

        detections = tracker.update_with_detections(
            detections
        )

        anchors = detections.get_anchors_coordinates(sv.Position.BOTTOM_CENTER)
        for (ax, ay), tid in zip(anchors, detections.tracker_id):
            tid = int(tid)
            side = "right" if ax >= line_x else "left"
            if tid not in track_last_side:
                track_last_side[tid] = side
            elif side != track_last_side[tid] and tid not in counted_ids:
                total_count += 1
                counted_ids.add(tid)
                track_last_side[tid] = side

        labels = []

        for cls, conf, tracker_id in zip(
                detections.class_id,
                detections.confidence,
                detections.tracker_id):

            names = model.model.names

            labels.append(
                f"{tracker_id} {names[cls]} {conf:.2f}"
            )

        line_zone.trigger(detections)

        annotated = frame.copy()

        annotated = box_annotator.annotate(
            scene=annotated,
            detections=detections
        )

        annotated = label_annotator.annotate(
            scene=annotated,
            detections=detections,
            labels=labels
        )

        line_annotator.annotate(
            annotated,
            line_counter=line_zone
        )

        # Custom crossing count (see track_last_side / counted_ids above) --
        # immune to jitter-induced double counting near the line.
        cv2.putText(
            annotated,
            f"Total Vehicles : {total_count}",
            (30,50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            3
        )

        sink.write_frame(annotated)

print("--------------------------------")
print("Vehicle Counting Finished")
print(f"Total Vehicles = {total_count}")
print(f"(for reference -- sv.LineZone raw in/out, jitter-prone: in={line_zone.in_count}, out={line_zone.out_count})")
print("--------------------------------")