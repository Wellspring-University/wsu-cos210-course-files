# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  algorithms.py: sorting, searching, a generator and a queue (Practical 4)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Written by hand so you can see and count the work. In real code you would use sorted() and bisect."""
from collections import deque

from .models import CLOSE_HOUR, OPEN_HOUR, TimeSlot


class Counter:
    """Counts comparisons so that two algorithms can be compared fairly."""

    def __init__(self):
        self.n = 0


def merge_sort(items, key=lambda x: x, counter=None):
    """Return a new sorted list. Divide and conquer: sort each half recursively, then merge."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, counter)
    right = merge_sort(items[mid:], key, counter)
    return merge(left, right, key, counter)


def merge(left, right, key=lambda x: x, counter=None):
    """Merge two sorted lists into one sorted list. Stable: on a tie the item from `left` comes first."""
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if counter:
            counter.n += 1
        if key(right[j]) < key(left[i]):
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def lower_bound(sorted_items, target, key=lambda x: x, counter=None):
    """Binary search: the index of the first item whose key is >= target (len(sorted_items) if none)."""
    lo, hi = 0, len(sorted_items)
    while lo < hi:
        mid = (lo + hi) // 2
        if counter:
            counter.n += 1
        if key(sorted_items[mid]) < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def linear_search(items, target, key=lambda x: x, counter=None):
    """The same answer as lower_bound, by looking at every item in turn."""
    for i, item in enumerate(items):
        if counter:
            counter.n += 1
        if not key(item) < target:
            return i
    return len(items)


def free_slots(bookings, day, length=1):
    """Generator: yield every free TimeSlot of `length` hours on `day`, given that day's bookings."""
    taken = set()
    for b in bookings:
        taken.update(range(b.slot.start, b.slot.end))
    for start in range(OPEN_HOUR, CLOSE_HOUR - length + 1):
        if not taken.intersection(range(start, start + length)):
            yield TimeSlot(day, start, start + length)


class Waitlist:
    """One first-in, first-out queue per key (a resource and a day)."""

    def __init__(self):
        self._queues = {}

    def join(self, key, request):
        q = self._queues.setdefault(key, deque())
        q.append(request)
        return len(q)

    def waiting(self, key):
        """The requests in order, oldest first (a copy, so the caller may remove while looping)."""
        return list(self._queues.get(key, ()))

    def remove(self, key, request):
        self._queues[key].remove(request)

    def __len__(self):
        return sum(len(q) for q in self._queues.values())
