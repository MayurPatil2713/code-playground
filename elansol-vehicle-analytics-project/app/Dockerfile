# Build on an NVIDIA DeepStream host. Select the image tag matching your CUDA and GPU platform.
FROM nvcr.io/nvidia/deepstream:7.1-triton-multiarch
WORKDIR /opt/app
COPY requirements.txt .
RUN python3 -m pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python3", "deepstream_app.py"]
