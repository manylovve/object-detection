Point = tuple[int, int]
Box = tuple[int, int, int, int]


def center(box: Box) -> Point:
    left, top, right, bottom = box
    return (left + right) // 2, (top + bottom) // 2


def merge_boxes(boxes: list[Box], gap: int) -> list[Box]:
    """Merge nearby boxes, checking again whenever the bounds expand."""
    pending = sorted(boxes, reverse=True)
    merged = []
    while pending:
        left, top, right, bottom = pending.pop()
        index = 0
        while index < len(pending):
            x1, y1, x2, y2 = pending[index]
            if x1 <= right + gap and x2 >= left - gap and y1 <= bottom + gap and y2 >= top - gap:
                pending.pop(index)
                left, top = min(left, x1), min(top, y1)
                right, bottom = max(right, x2), max(bottom, y2)
                index = 0
            else:
                index += 1
        merged.append((left, top, right, bottom))
    return merged
