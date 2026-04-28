class EventEmitter:
    def __init__(self):
        self._listeners = {}

    def on(self, event, callback):
        self._listeners.setdefault(event, []).append(callback)

    def emit(self, event, *args):
        for cb in self._listeners.get(event, []):
            cb(*args)

emitter = EventEmitter()
emitter.on('data', lambda x: print(f"Listener 1: {x}"))
emitter.on('data', lambda x: print(f"Listener 2: {x*2}"))
emitter.emit('data', 10)
