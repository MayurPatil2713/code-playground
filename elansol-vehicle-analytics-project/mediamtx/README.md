# MediaMTX and RTSP

Use this configuration to accept an FFmpeg publisher on `rtsp://localhost:8554/traffic`.

## Publish a local MP4

```powershell
ffmpeg -re -stream_loop -1 -i C:\path\to\traffic.mp4 -c:v libx264 -preset veryfast -tune zerolatency -f rtsp -rtsp_transport tcp rtsp://localhost:8554/traffic
```

## Verify

Open VLC, choose **Media > Open Network Stream**, then enter:

```text
rtsp://localhost:8554/traffic
```

This is pending until MediaMTX, FFmpeg and VLC are installed. Do not expose port 8554 to the public internet.
