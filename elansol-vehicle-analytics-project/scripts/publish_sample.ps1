param(
  [Parameter(Mandatory=$true)][string]$VideoPath
)
# Loops a local traffic clip into the RTSP endpoint consumed by DeepStream.
ffmpeg -re -stream_loop -1 -i $VideoPath -c:v libx264 -preset veryfast -tune zerolatency -f rtsp -rtsp_transport tcp rtsp://localhost:8554/traffic
