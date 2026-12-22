"""Test sensitivity using only the separate page inventories."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t826_position import OUT, READINGS, Random, prepare, require, seed, table, test, toy


def passed(negatives,plants):
    return negatives<=10 and plants>=80


def run(dl):
    require(passed(10,80) and not passed(11,80) and not passed(10,79),"gate limits")
    models,checks = prepare(dl)
    checks["toy"] = toy()
    for name,blob in checks.items():
        require(blob==(OUT/(name+".csv")).read_bytes(),"changed "+name)
    summary,records = [],[]
    for rd in READINGS:
        model = models[rd,"B"]
        calls = []
        for arm,k in (("negative",1),("plant",3)):
            hits = 0
            for i in range(1,101):
                draw_seed = seed(rd,"B",k,i)
                test_seed = seed(rd,"B",k+1,i)
                rng = Random(draw_seed)
                if arm=="plant":
                    assigned,kept = model.plant(rng)
                else:
                    assigned,kept = model.draw(rng),0
                target,draws,rank = test(model,assigned,test_seed,999)
                called = int(rank<=50)
                hits += called
                records.append([rd,arm,i,draw_seed,test_seed,kept,f"{target/model.denom:.10f}",
                                draws.count(target),rank-1,f"{rank/1000:.3f}",called])
            calls.append(hits)
            print(rd,arm,hits,flush=True)
        summary.append([rd,*calls,"pass" if passed(*calls) else "fail"])
    status = "eligible" if all(r[-1]=="pass" for r in summary) else "untestable"
    return {"trials.csv":table("reading arm trial assignment_seed shuffle_seed selected_strings "
                               "synthetic_D ties at_or_below p called",records),
            "gate.csv":table("reading negative_calls plant_calls gate",summary),
            "status.txt":(status+"\n").encode()}


if __name__=="__main__":
    outputs = run(Path(sys.argv[1]))
    for name,blob in outputs.items():
        path = OUT/name
        if "--verify" in sys.argv:
            require(path.read_bytes()==blob,"replay "+name)
        else:
            path.write_bytes(blob)
    print(outputs["status.txt"].decode(),end="")
