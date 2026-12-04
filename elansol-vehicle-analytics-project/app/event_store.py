"""Non-blocking, batched PostgreSQL event writer for DeepStream pad probes."""
from __future__ import annotations

from dataclasses import dataclass
from queue import Queue, Empty
from threading import Event, Thread
from typing import Optional
import logging
import time

import psycopg2

LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class VehicleEvent:
    vehicle_id: int
    color: str
    direction: str
    confidence: float
    bbox_left: float
    bbox_top: float
    bbox_width: float
    bbox_height: float
    source_id: str


class AsyncEventStore:
    """Keeps database I/O off the GStreamer streaming thread.

    The probe only enqueues a small event. A single worker reconnects and retries batches,
    preventing a brief database outage from stalling inference.
    """

    INSERT = """
        INSERT INTO vehicle_events
        (vehicle_id, color, direction, confidence, bbox_left, bbox_top, bbox_width, bbox_height, source_id)
        VALUES (%(vehicle_id)s, %(color)s, %(direction)s, %(confidence)s,
                %(bbox_left)s, %(bbox_top)s, %(bbox_width)s, %(bbox_height)s, %(source_id)s)
    """

    def __init__(self, dsn: str, max_queue: int = 10000) -> None:
        self.dsn, self.queue, self.stop_event = dsn, Queue(max_queue), Event()
        self.worker = Thread(target=self._run, name="postgres-event-writer", daemon=True)

    def start(self) -> None:
        self.worker.start()

    def put(self, event: VehicleEvent) -> bool:
        try:
            self.queue.put_nowait(event)
            return True
        except Exception:
            LOG.warning("event queue full; dropping vehicle id=%s", event.vehicle_id)
            return False

    def close(self) -> None:
        self.stop_event.set()
        self.worker.join(timeout=5)

    def _run(self) -> None:
        connection: Optional[object] = None
        while not self.stop_event.is_set():
            try:
                event = self.queue.get(timeout=0.5)
            except Empty:
                continue
            batch = [event]
            while len(batch) < 50:
                try: batch.append(self.queue.get_nowait())
                except Empty: break
            try:
                if connection is None or connection.closed:
                    connection = psycopg2.connect(self.dsn)
                with connection.cursor() as cursor:
                    cursor.executemany(self.INSERT, [item.__dict__ for item in batch])
                connection.commit()
            except Exception:
                LOG.exception("failed to persist %d vehicle events; retrying", len(batch))
                if connection:
                    connection.rollback()
                    connection.close()
                    connection = None
                for item in batch:
                    self.queue.put(item)
                time.sleep(2)
