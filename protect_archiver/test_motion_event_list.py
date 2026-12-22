import re

from datetime import datetime

import responses as responses_

from protect_archiver.dataclasses import Camera
from protect_archiver.downloader.get_motion_event_list import get_motion_event_list


class StubSession:
    authority = "https://unifi:443"
    base_path = "/proxy/protect/api"
    verify_ssl = False

    def get_api_token(self) -> str:
        return "token"


def _motion_event(event_id: str, camera_id: str) -> dict:
    return {
        "id": event_id,
        "start": 1645574400000,
        "end": 1645574700000,
        "camera": camera_id,
        "score": 80,
        "thumbnail": f"thumbnail-{event_id}",
        "heatmap": f"heatmap-{event_id}",
    }


def test_get_motion_event_list_with_unknown_camera() -> None:
    camera = Camera(
        id="exteriorCameraId",
        name="Exterior",
        recording_start=datetime(2020, 1, 8, 23, 26, 9, 586000),
    )

    with responses_.RequestsMock() as rsps:
        rsps.add(
            responses_.GET,
            re.compile(r"https://unifi:443/proxy/protect/api/events\?.*"),
            json=[
                _motion_event("event-1", "exteriorCameraId"),
                _motion_event("event-2", "removedCameraId"),
            ],
        )

        motion_events = get_motion_event_list(
            StubSession(),
            datetime(2022, 2, 23),
            datetime(2022, 2, 28),
            [camera],
        )

    assert [event.id for event in motion_events] == ["event-1", "event-2"]
