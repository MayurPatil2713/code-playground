# Introduction video script (45-60 seconds)

Hello, I’m **[your name]**. I built this project as a real-time vehicle analytics system for a traffic camera.

The goal is not simply to detect cars frame by frame. The pipeline must consistently identify a vehicle, classify its color, track it over time, and create one reliable analytics event only when it crosses a virtual boundary.

MediaMTX receives the RTSP stream. NVIDIA DeepStream performs GPU-accelerated detection, tracking, and color classification. The line-crossing event is written asynchronously to PostgreSQL, and a React dashboard polls a small read-only API to present totals, color distribution, and the newest events.

In the walkthrough, I’ll show the architecture, the tracker-aware DeepStream logic, and a live event flowing from the video stream into the dashboard.
