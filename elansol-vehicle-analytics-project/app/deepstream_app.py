"""DeepStream RTSP vehicle analytics: detector -> tracker -> color classifier -> event store."""
from __future__ import annotations

import configparser
import logging
import sys

import gi
gi.require_version("Gst", "1.0")
from gi.repository import GLib, Gst
import pyds

from config import Settings
from event_store import AsyncEventStore, VehicleEvent
from line_counter import LineCounter

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOG = logging.getLogger(__name__)
VEHICLE_CLASS_IDS = {0, 1, 2, 3}  # Update to match the configured PGIE label map.


def make(factory: str, name: str):
    element = Gst.ElementFactory.make(factory, name)
    if not element:
        raise RuntimeError(f"Could not create {factory}:{name}")
    return element


def configure_tracker(tracker, path: str) -> None:
    parser = configparser.ConfigParser()
    parser.read(path)
    for key, value in parser["tracker"].items():
        prop = key.replace("_", "-")
        if key in {"tracker-width", "tracker-height", "gpu-id"}: value = int(value)
        elif key == "enable-batch-process": value = int(value)
        tracker.set_property(prop, value)


def classifier_color(obj_meta) -> str:
    """Read SGIE classifier metadata attached to the tracked vehicle object."""
    labels = []
    classifier_list = obj_meta.classifier_meta_list
    while classifier_list:
        classifier_meta = pyds.NvDsClassifierMeta.cast(classifier_list.data)
        label_list = classifier_meta.label_info_list
        while label_list:
            label = pyds.NvDsLabelInfo.cast(label_list.data)
            if label.result_label:
                labels.append(label.result_label)
            label_list = label_list.next
        classifier_list = classifier_list.next
    return labels[0] if labels else "unknown"


def osd_sink_probe(_pad, info, context):
    gst_buffer = info.get_buffer()
    if not gst_buffer:
        return Gst.PadProbeReturn.OK
    batch_meta = pyds.gst_buffer_get_nvds_batch_meta(hash(gst_buffer))
    frame_list = batch_meta.frame_meta_list
    while frame_list:
        frame_meta = pyds.NvDsFrameMeta.cast(frame_list.data)
        object_list = frame_meta.obj_meta_list
        while object_list:
            obj = pyds.NvDsObjectMeta.cast(object_list.data)
            # The tracker assigns UNTRACKED_OBJECT_ID before it has a stable identity.
            if obj.class_id in VEHICLE_CLASS_IDS and obj.object_id != 0xFFFFFFFFFFFFFFFF:
                rect = obj.rect_params
                center_y = rect.top + rect.height / 2
                direction = context["counter"].update(obj.object_id, center_y)
                if direction:
                    context["store"].put(VehicleEvent(
                        vehicle_id=obj.object_id, color=classifier_color(obj), direction=direction,
                        confidence=float(obj.confidence), bbox_left=float(rect.left), bbox_top=float(rect.top),
                        bbox_width=float(rect.width), bbox_height=float(rect.height), source_id=context["settings"].source_id,
                    ))
                    LOG.info("counted vehicle=%s color=%s direction=%s", obj.object_id, classifier_color(obj), direction)
            object_list = object_list.next
        frame_list = frame_list.next
    return Gst.PadProbeReturn.OK


def main() -> int:
    settings = Settings()
    Gst.init(None)
    store = AsyncEventStore(settings.pg_dsn); store.start()
    pipeline = Gst.Pipeline.new("vehicle-analytics")
    source, depay, parse, decoder = make("rtspsrc", "source"), make("rtph264depay", "depay"), make("h264parse", "parse"), make("nvv4l2decoder", "decoder")
    streammux, pgie, tracker, sgie = make("nvstreammux", "streammux"), make("nvinfer", "vehicle-detector"), make("nvtracker", "tracker"), make("nvinfer", "vehicle-color")
    convert, osd, sink = make("nvvideoconvert", "convert"), make("nvdsosd", "osd"), make("fakesink", "sink")
    source.set_property("location", settings.rtsp_url); source.set_property("latency", 200)
    streammux.set_property("width", 1920); streammux.set_property("height", 1080); streammux.set_property("batch-size", 1); streammux.set_property("live-source", 1)
    pgie.set_property("config-file-path", settings.pgie_config); sgie.set_property("config-file-path", settings.sgie_config)
    configure_tracker(tracker, settings.tracker_config)
    for item in [source, depay, parse, decoder, streammux, pgie, tracker, sgie, convert, osd, sink]: pipeline.add(item)
    depay.link(parse); parse.link(decoder); pgie.link(tracker); tracker.link(sgie); sgie.link(convert); convert.link(osd); osd.link(sink)
    decoder.get_static_pad("src").link(streammux.get_request_pad("sink_0")); streammux.link(pgie)
    source.connect("pad-added", lambda _src, pad: pad.link(depay.get_static_pad("sink")))
    context = {"settings": settings, "counter": LineCounter(settings.line_y, settings.line_deadband), "store": store}
    osd.get_static_pad("sink").add_probe(Gst.PadProbeType.BUFFER, osd_sink_probe, context)
    loop = GLib.MainLoop()
    bus = pipeline.get_bus(); bus.add_signal_watch(); bus.connect("message", lambda _bus, message: loop.quit() if message.type in (Gst.MessageType.ERROR, Gst.MessageType.EOS) else None)
    pipeline.set_state(Gst.State.PLAYING)
    try: loop.run()
    finally:
        pipeline.set_state(Gst.State.NULL); store.close()
    return 0


if __name__ == "__main__": sys.exit(main())
