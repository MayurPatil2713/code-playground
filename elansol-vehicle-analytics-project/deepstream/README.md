# DeepStream integration status

**Status: implemented configuration/code templates; execution pending a compatible NVIDIA GPU environment.**

The required graph is `nvstreammux -> primary nvinfer -> nvtracker (NvDCF) -> secondary nvinfer -> custom line-crossing probe`.

- `pgie_vehicle_detector.txt` is the full-frame primary detector configuration.
- `sgie_colour_classifier.txt` has `process-mode=2` and `operate-on-gie-id=1`, so it classifies primary-detector vehicle crops.
- `tracker.yml` configures NvDCF.
- `src/line_counter.py` prevents the same tracker ID from being recorded twice for the same direction.

Before running, use a Linux/WSL2 host with a supported NVIDIA GPU, DeepStream SDK, matching TensorRT engine, and actual detector/colour model artifacts. Update vehicle class IDs and model output settings to match the selected models.
