from collections import deque
from dataclasses import dataclass
from math import dist

from .geometry import Box, Point, center


@dataclass
class Track:
    id: int
    box: Box
    trail: deque[Point]
    missed: int = 0


class CentroidTracker:
    def __init__(self, max_distance: int = 60, max_missed: int = 8, trail_length: int = 100):
        self.max_distance = max_distance
        self.max_missed = max_missed
        self.trail_length = trail_length
        self.tracks: dict[int, Track] = {}
        self.next_id = 1

    def update(self, boxes: list[Box]) -> list[Track]:
        centers = [center(box) for box in boxes]
        candidates = sorted(
            (dist(track.trail[-1], point), track.id, index)
            for track in self.tracks.values()
            for index, point in enumerate(centers)
        )
        matched_tracks: set[int] = set()
        matched_boxes: set[int] = set()
        visible = []
        for distance, track_id, index in candidates:
            if distance > self.max_distance:
                break
            if track_id in matched_tracks or index in matched_boxes:
                continue
            track = self.tracks[track_id]
            track.box = boxes[index]
            track.trail.append(centers[index])
            track.missed = 0
            visible.append(track)
            matched_tracks.add(track_id)
            matched_boxes.add(index)

        for track_id in self.tracks.keys() - matched_tracks:
            track = self.tracks[track_id]
            track.missed += 1
            if track.missed > self.max_missed:
                del self.tracks[track_id]

        for index, box in enumerate(boxes):
            if index not in matched_boxes:
                trail = deque([centers[index]], maxlen=self.trail_length)
                track = Track(self.next_id, box, trail)
                self.tracks[track.id] = track
                self.next_id += 1
                visible.append(track)
        return visible
