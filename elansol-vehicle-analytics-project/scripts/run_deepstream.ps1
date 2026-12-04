# Requires Docker Desktop with NVIDIA Container Toolkit / GPU support.
$root = Split-Path -Parent $PSScriptRoot
docker build -t vehicle-deepstream "$root/app"
docker run --rm --gpus all --network assignment-computer-vision-intern-assignment-computer_default `
  -e RTSP_URL=rtsp://mediamtx:8554/traffic `
  -e DATABASE_URL=postgresql://analytics:analytics@postgres:5432/vehicle_analytics `
  -v "${root}/app/models:/opt/app/models" vehicle-deepstream
