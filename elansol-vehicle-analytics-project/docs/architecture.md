# Architecture

```text
Local traffic MP4 -> FFmpeg -> MediaMTX RTSP -> NVIDIA DeepStream (GPU only)
                                                   | PGIE -> NvDCF -> SGIE -> line probe
                                                   v
                                               PostgreSQL
                                                   v
                                             FastAPI API
                                                   v
                                           React dashboard
```

FastAPI is the read/write integration boundary for the dashboard. DeepStream may insert events directly through an asynchronous database worker; this prevents database latency from blocking the GStreamer streaming thread.
