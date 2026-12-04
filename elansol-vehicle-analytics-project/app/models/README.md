# Model placement

Place model artifacts in this directory before starting DeepStream. They are excluded from Git.

- `trafficcamnet.onnx` and `trafficcamnet_labels.txt` - primary detector.
- `vehicle_color.onnx` and `vehicle_color_labels.txt` - secondary color classifier.

Update the two config files in `../configs/` if your model uses different output names, labels, or class IDs. The provided primary configuration assumes class IDs `0..3` are vehicle categories; keep `VEHICLE_CLASS_IDS` in `deepstream_app.py` in sync.
