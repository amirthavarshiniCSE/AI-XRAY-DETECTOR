"""Observe layer outputs, including layers inside nested models."""
from contextlib import contextmanager


def walk_layers(model, prefix=""):
    """Yields (path, layer) for every layer, descending into nested models."""
    for layer in getattr(model, "layers", []):
        path = f"{prefix}{layer.name}"
        yield path, layer
        yield from walk_layers(layer, f"{path}/")


@contextmanager
def observe(layers, callback):
    """Temporarily wraps layer.call so callback(path, output) sees each output."""
    originals = []
    try:
        for path, layer in layers:
            original = layer.call
            had_own = "call" in layer.__dict__

            def wrapped(*args, _original=original, _path=path, **kwargs):
                output = _original(*args, **kwargs)
                callback(_path, output)
                return output

            originals.append((layer, original, had_own))
            object.__setattr__(layer, "call", wrapped)
        yield
    finally:
        for layer, original, had_own in originals:
            if had_own:
                object.__setattr__(layer, "call", original)
            else:
                layer.__dict__.pop("call", None)
