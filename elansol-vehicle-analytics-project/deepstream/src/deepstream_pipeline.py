"""GPU-only DeepStream integration. This file has not been executed on this Intel-only laptop."""
import os
import sys
import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst
import pyds
from line_counter import LineCounter

VEHICLE_CLASS_IDS = {0, 1, 2, 3}  # Must match the primary detector's label map.
counter = LineCounter(float(os.getenv("COUNT_LINE_Y", "540")))

def color_from_sgie(object_meta):
    """Return the first SGIE label attached to this vehicle crop, or unknown."""
    classifications = object_meta.classifier_meta_list
    while classifications:
        classifier = pyds.NvDsClassifierMeta.cast(classifications.data)
        labels = classifier.label_info_list
        if labels:
            result = pyds.NvDsLabelInfo.cast(labels.data).result_label
            return result or "unknown"
        classifications = classifications.next
    return "unknown"

def probe_callback(_pad, info, _data):
    """Called by GStreamer per buffer; never perform slow database work directly here."""
    buffer = info.get_buffer()
    batch = pyds.gst_buffer_get_nvds_batch_meta(hash(buffer))
    frames = batch.frame_meta_list
    while frames:
        frame = pyds.NvDsFrameMeta.cast(frames.data)
        objects = frame.obj_meta_list
        while objects:
            obj = pyds.NvDsObjectMeta.cast(objects.data)
            if obj.class_id in VEHICLE_CLASS_IDS and obj.object_id != 0xFFFFFFFFFFFFFFFF:
                rect = obj.rect_params
                direction = counter.update(obj.object_id, rect.top + rect.height / 2)
                if direction:
                    # Send this event to a background PostgreSQL writer/API queue.
                    print({"vehicle_id": obj.object_id, "vehicle_color": color_from_sgie(obj), "direction": direction})
            objects = objects.next
        frames = frames.next
    return Gst.PadProbeReturn.OK

if __name__ == "__main__":
    print("Integration module: assemble nvstreammux -> PGIE nvinfer -> nvtracker -> SGIE nvinfer, then attach probe_callback.")
