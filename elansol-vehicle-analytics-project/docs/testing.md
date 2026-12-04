# Testing report

| Area | Status | Evidence / next command |
| --- | --- | --- |
| Pure crossing logic | Tested locally - passed | Direct Python assertions verified one `IN` and one `OUT` per tracker ID/direction, with no repeated `IN`. Pytest is not installed. |
| PostgreSQL schema | Pending | Requires PostgreSQL installation and `psql -f database/schema.sql`. |
| FastAPI | Pending | Requires virtual environment and a live PostgreSQL connection. |
| React build | Pending | `npm install` did not produce `node_modules` in this environment; Vite was therefore unavailable. |
| MediaMTX/RTSP/VLC | Pending | Required tools are not installed. |
| DeepStream PGIE/SGIE/tracker | Pending GPU | No compatible NVIDIA GPU is available locally. |

Demo records must always use `source=DEMO`; DeepStream-produced records use `source=DEEPSTREAM`.
