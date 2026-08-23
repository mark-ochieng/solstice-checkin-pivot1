"""
Simulated message queue for publishing print requests.

Named PrintRequestQueue (not `queue`) to avoid shadowing Python's
built-in `queue` standard library module - a real blocker encountered
during Day 1-2 solo recon.
"""

from collections import deque


class PrintRequestQueue:
    def __init__(self):
            self._queue = deque()

                def publish(self, print_request):
                        self._queue.append(print_request)

                            def consume(self):
                                    if not self._queue:
                                                return None
                                                        return self._queue.popleft()

                                                            def __len__(self):
                                                                    return len(self._queue)
                                                                    