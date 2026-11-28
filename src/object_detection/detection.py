from collections import deque

import cv2
import numpy as np
from numpy.typing import NDArray

from .geometry import Box, merge_boxes

Frame = NDArray[np.uint8]


class FrameDifference:
    def __init__(self, min_area: int, threshold: int = 20, merge_gap: int = 30):
        self.min_area = min_area
        self.threshold = threshold
        self.merge_gap = merge_gap
        self.previous: Frame | None = None

    def detect(self, gray: Frame) -> list[Box]:
        previous, self.previous = self.previous, gray
        if previous is None:
            return []

        diff = cv2.absdiff(previous, gray)
        blurred = cv2.GaussianBlur(diff, (7, 7), 0)
        _, mask = cv2.threshold(blurred, self.threshold, 255, cv2.THRESH_BINARY)
        mask = cv2.dilate(mask, None, iterations=3)
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        boxes = []
        for contour in contours:
            if cv2.contourArea(contour) >= self.min_area:
                x, y, width, height = cv2.boundingRect(contour)
                boxes.append((x, y, x + width, y + height))
        return merge_boxes(boxes, self.merge_gap)


class BackgroundDifference:
    """Compare against five preceding frames and scan for motion on a grid."""

    def __init__(self, min_area: int, threshold: int = 50, merge_gap: int = 30):
        self.min_area = min_area
        self.threshold = threshold
        self.merge_gap = merge_gap
        self.previous: deque[Frame] = deque(maxlen=5)

    def detect(self, gray: Frame) -> list[Box]:
        if len(self.previous) < self.previous.maxlen:
            self.previous.append(gray)
            return []

        background = np.rint(np.mean(self.previous, axis=0)).astype(np.uint8)
        self.previous.append(gray)
        moving = cv2.absdiff(gray, background) > self.threshold
        boxes = []
        for grid_y, grid_x in np.argwhere(moving[::10, ::10]):
            y, x = int(grid_y) * 10, int(grid_x) * 10
            rows, cols = np.nonzero(moving[y:y + 30:3, x:x + 30:3])
            width, height = int(cols.max()) * 3, int(rows.max()) * 3
            if width * height >= self.min_area:
                boxes.append((x, y, x + width, y + height))
        return merge_boxes(boxes, self.merge_gap)
