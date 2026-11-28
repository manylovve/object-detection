from unittest import TestCase

from object_detection.tracking import CentroidTracker


class CentroidTrackerTests(TestCase):
    def test_moving_detection_keeps_its_id_and_accumulates_a_trail(self):
        tracker = CentroidTracker(max_distance=10, trail_length=2)
        first, = tracker.update([(0, 0, 10, 10)])

        second, = tracker.update([(2, 0, 12, 10)])
        third, = tracker.update([(4, 0, 14, 10)])

        self.assertEqual((second.id, third.id), (first.id, first.id))
        self.assertEqual(list(third.trail), [(7, 5), (9, 5)])

    def test_track_can_reappear_then_expires(self):
        tracker = CentroidTracker(max_missed=1)
        first, = tracker.update([(0, 0, 10, 10)])
        self.assertEqual(tracker.update([]), [])
        matched, = tracker.update([(2, 0, 12, 10)])
        self.assertEqual(matched.id, first.id)

        tracker.update([])
        tracker.update([])
        replacement, = tracker.update([(2, 0, 12, 10)])
        self.assertNotEqual(replacement.id, first.id)
