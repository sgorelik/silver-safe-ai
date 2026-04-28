from collections import deque

class Queue:
    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._data.popleft()

    def is_empty(self):
        return len(self._data) == 0

q = Queue()
q.enqueue("first"); q.enqueue("second"); q.enqueue("third")
print(q.dequeue())
print(q.dequeue())
