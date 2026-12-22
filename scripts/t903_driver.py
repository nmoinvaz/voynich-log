"""Replay local producer scores with one changed parser setting in memory."""
import builtins
from contextlib import ExitStack, redirect_stdout
from importlib import import_module
import io
import re
import runpy
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t903_gate as gate
from t903_gate import R, read, save, require

REPO, DL = Path(sys.argv[1]), Path(sys.argv[4])
VERIFY = "--verify" in sys.argv
ARGS = [int(x) for x in sys.argv[5:] if x.isdigit()]
ORIG = sys.argv[:5]
NAMES = {"ZL3b-n.txt", "IT2a-n.txt"}


def change(stack, n, mode):
    # Keep original file identities. Change the text stream only at parse time.
    old = builtins.open
    def view(path, access="r", *args, **kwargs):
        if (isinstance(path,(str,Path)) and Path(path).name in NAMES and access in ("r","rt")):
            with old(path,access,*args,**kwargs) as f:
                return io.StringIO(gate.recode(f.read(), mode))
        return old(path,access,*args,**kwargs)
    bind = lambda obj, attr, value: stack.enter_context(patch.object(obj, attr, value))
    if mode == "glyph":
        import vx
        if n in (897,898):
            g = import_module(f"t{n}_gate")
            original = g.records
            def records(*args, **kwargs):
                # Apply the alternate units only to manuscript data.
                if (n == 898 and "toy" in args[0]) or (n == 897 and args[0][0][0] == "p"):
                    yield from original(*args, **kwargs)
                else:
                    with patch.object(vx.sc, "TOK", re.compile("[a-z]")):
                        yield from original(*args, **kwargs)
            bind(g,"records",records)
        else:
            bind(vx.sc,"TOK",re.compile("[a-z]"))
        if n == 863:
            import t863_gate as g
            original = g.inventory
            def inventory(path):
                with patch.object(inventory_module.original, "G", re.compile("[a-z]")):
                    return original(path)
            import t840_gate as inventory_module
            bind(g, "inventory", inventory)
    if mode in ("glyph","apostrophe") and n in (842,854,875):
        import t806_tie as t
        import inspect
        source = inspect.getsource(t.parse)
        a,b = (("c[tkpf]h|ch|sh|","") if mode == "glyph" else ("[{}']","[{}]"))
        require(source.count(a) == 1, "parser hook")
        namespace = {"re":re}
        exec(source.replace(a,b),namespace)
        bind(t,"parse",namespace["parse"])
        probe = t.parse("ckh.a'b")
        require(len(probe[0][0]) == (3 if mode == "glyph" else 1) and
                len(probe[1][0]) == (2 if mode == "glyph" else 3), "compound/apostrophe probe")
    elif mode not in ("native","glyph"):
        bind(io,"open",view)
        bind(builtins,"open",view)
    return bind


def compact(n, path):
    filters = {841:("scope","pooled"), 849:("group","clear drawing"), 850:("parity","0"),
               853:("scope","pooled"), 860:("section","pooled"), 862:("arm","AB"),
               863:("arm","all"), 876:("sample","all"), 888:("arm","all"),
               897:("arm","last"), 898:("arm","all")}
    cols = {841:"reading edges S reduction_pct p",849:"reading group edges R p",
            850:"reading pairs R p",853:"reading slots observed expected ratio p",
            860:"comparable ZL_longer IT_longer D p",861:"edges matches expected ratio p",
            862:"X plume Y loop expected_X upper_p",863:"reading X labels expected_X upper_p",
            876:"reading X lines expected_X upper_p",888:"reading long rest long_pf expected upper_p",
            897:"cells informative matched_targets matched_target_flags expected MH upper_p",
            898:"reading informative matched_targets matched_target_flags expected MH upper_p"}
    col, keep = filters.get(n, (None,""))
    rows = [r for r in read(path) if (not col or r[col] in keep.split())
            and (n!=860 or r["sample"]=="T412b") and (n!=897 or r["reading"]=="ZL3b")]
    require(rows, "archive "+str(n))
    return " / ".join(" ".join(r[k] for k in cols[n].split()) for r in rows)


def frozen(n, mode, tmp, bind):
    module = import_module("t%d_gate"%n) if n != 849 else import_module("t849_calibrate")
    ref = R/f"t{n}"
    if n == 897:
        (tmp/"t847").symlink_to(R/"t847", target_is_directory=True)
        tmp = tmp/"t897"
        tmp.mkdir()
    for path in ref.glob("*.csv"):
        if path.stem != "score":
            shutil.copyfile(path, tmp/path.name)
    if n == 876:
        base = module.base
        for attr in ("OUT","FROZEN","interior","Random","fixture"):
            bind(base,attr,getattr(base,attr))
        configure = module.configure
        def config():
            configure()
            base.OUT = tmp
        bind(module,"configure",config)
    else:
        bind(module,"OUT",tmp)
    log = io.StringIO()
    with redirect_stdout(log):
        runpy.run_path(str(HERE/f"t{n}_score.py"),run_name="__main__")
    value = compact(n,tmp/"score.csv")
    if mode == "native":
        require(value == compact(n,ref/"score.csv"), (n,value))
    return value, log.getvalue().strip().splitlines()[-1]


def one(n, mode):
    with TemporaryDirectory() as folder, ExitStack() as stack:
        sys.argv = ORIG.copy()
        bind = change(stack,n,mode)
        return frozen(n,mode,Path(folder),bind)


def main():
    sys.argv = ORIG + ["--verify"]
    gate.fixture()
    gate.controls()
    plans = gate.plans()
    for n in ARGS:
        code, evidence, fields = plans[n]
        base, call = one(n, "native")
        rows = [("native","baseline",base,call)]
        for mode, status in zip(gate.STEPS,code):
            if status not in "DS":
                continue
            try:
                value, new = one(n,mode)
            except (ValueError,AssertionError,SystemExit) as exc:
                if not re.search("pilot |frozen margins|parent |parents|pilot margins|T412b|inventory|T412b|T527|T841|replay |margins|word count|changed |slots|sample|unsigned|sources|check failed|eligible|source changed", str(exc)):
                    raise
                rows.append((mode,"guard",str(exc),"stop"))
            else:
                rows.append((mode,"same" if value == base else "moved",value,new))
        sys.argv = ORIG + (["--verify"] if VERIFY else [])
        save(f"t{n}", "change result values call",rows)
        print(n, rows, flush=True)


if __name__ == "__main__":
    main()
