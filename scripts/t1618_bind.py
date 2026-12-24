"""T1618: anomaly_map.build with each language's own tables bound, anomaly_map left unchanged.

build() stores model[L] = (odd, pos, pmi) inside its loop; the three close over the loop's locals.
A trace on build's frame replaces each tuple, right after it is stored, with copies of the same code
objects closed over fresh cells that hold that pass's tables."""
import contextlib, inspect, sys, types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


@contextlib.contextmanager
def argv(*args):
    """Several repo modules read sys.argv (REPO BIBLES WORK DL) when imported."""
    old, sys.argv = sys.argv, ["t1618", *map(str, args)]
    try:
        yield
    finally:
        sys.argv = old


with argv("", "", "", ""):
    import anomaly_map as am  # noqa: E402

COMMITTED = am.zl_lines
KEEP, DELETE = r'r"\{([^}]*)\}", r"\1",', r'r"\{([^}]*)\}", "",'


def freeze(f):
    cells = tuple(types.CellType(c.cell_contents) for c in f.__closure__)
    return types.FunctionType(f.__code__, f.__globals__, f.__name__, f.__defaults__, cells)


def braces_deleted(fn):
    """fn rebuilt so that the letters inside {...} are deleted, not kept."""
    src = inspect.getsource(fn)
    assert src.count(KEEP) == 1, fn.__name__
    env = dict(fn.__globals__)
    exec(src.replace(KEEP, DELETE), env)
    return env[fn.__name__]


def build(repo, dl, fixed, braces=True):
    """am.build(repo), returning (folios, edges, place). braces=False deletes brace letters."""
    am.zl_lines = COMMITTED if braces else braces_deleted(COMMITTED)
    done = set()

    def local(frame, event, arg):
        model = frame.f_locals.get("model")
        if model:
            for lang in list(model):
                if lang not in done:
                    model[lang] = tuple(freeze(f) for f in model[lang])
                    done.add(lang)
        if len(done) == 2:
            frame.f_trace_lines = False
        return local

    def tracer(frame, event, arg):
        return local if frame.f_code is am.build.__code__ else None

    with argv(repo, "", "", dl):
        try:
            if fixed:
                sys.settrace(tracer)
            out = am.build(Path(repo))
        finally:
            sys.settrace(None)
            am.zl_lines = COMMITTED
    assert not fixed or done == {"A", "B"}, done
    return out
