"""T457: Timm and Schinner's generator run in scribe batches, and control C2. Plan: results/t457/plan.md.

Their Java source is copied to a temporary folder, one expression is replaced so a page can have its own line count, and it is
built there with the driver below. The driver runs one batch after another in one process.
Usage: python -I -B t457_batches.py SCRIPTS DL OUTDIR WORKDIR [ARM ...] [--java DIR]   C2 runs first each time; WORKDIR must be new."""
import argparse, hashlib, json, math, random, re, shutil, subprocess, sys
from pathlib import Path

SEEDS, MODEL = range(20), "pchal shal shorchdy okeor okain shedy pchedy qotchedy qotar ol lkar"
ARMS = ("D", "DX", "C", "Q", "L", "N", "V", "U")
DRIVER = r"""
package de.voynich.text;
import de.voynich.text.util.Config;
import java.io.*; import java.nio.file.*; import java.util.*;

/** Jobs from a tab-separated file: run, batch, writer, seed, page source, starting line, page quotas, own pages (1) or 29 lines (0). */
public class Batches {
    static int[] ends, lens;

    static int pageLength(int line, int dflt) {
        if (ends == null) return dflt;
        int k = Arrays.binarySearch(ends, line);
        return lens[Math.min(k >= 0 ? k + 1 : -k - 1, lens.length - 1)];
    }

    static List<String> write(Properties conf, int[] rows, int lines) throws Exception {
        ends = null; lens = null;
        if (rows != null) {
            lens = rows.clone(); ends = new int[rows.length]; int s = 0;
            for (int i = 0; i < rows.length; i++) { s += rows[i]; ends[i] = s; }
            lines = s;
        }
        conf.setProperty("text.lines_to_create", "" + lines);
        SelfCitationTextGenerator g = new SelfCitationTextGenerator();
        java.lang.reflect.Field f = SelfCitationTextGenerator.class.getDeclaredField("generatedText"); f.setAccessible(true);
        @SuppressWarnings("unchecked") List<String> t = (List<String>) f.get(g);
        return t;
    }

    static int count(String line) { return line.isEmpty() ? 0 : line.split(" ").length; }

    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(a[1]), false, "UTF-8");
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        java.lang.reflect.Field c = Config.class.getDeclaredField("CONFIG"); c.setAccessible(true);
        Properties conf = (Properties) c.get(null);
        Map<String, String> last = new HashMap<>();
        for (String row : Files.readAllLines(Paths.get(a[0]))) {
            String[] j = row.split("\t", -1);
            String key = j[0] + "/" + j[2], start = j[5].isEmpty() ? last.get(key) : j[5];
            boolean own = j[7].equals("1");
            int[] quota = j[6].equals("raw") ? null : Arrays.stream(j[6].split(",")).mapToInt(Integer::parseInt).toArray();
            conf.setProperty("method.sourceChooser", j[4]);
            conf.setProperty("text.initial_line", start);
            int seed = Integer.parseInt(j[3]), failed = 0, total = quota == null ? 0 : Arrays.stream(quota).sum();
            int[] rows = null;
            if (own) { rows = new int[quota.length]; for (int i = 0; i < rows.length; i++) rows[i] = (quota[i] + 6) / 7 + 1 + (i == 0 ? 1 : 0); }
            int lines = quota == null ? 1200 : total / 7 + 3;
            List<List<String>> pages = null; List<String> t = null;
            while (pages == null) {
                conf.setProperty("method.random.pseudo.seed", "" + seed);
                try { t = write(conf, rows, lines); } catch (IllegalStateException e) { failed++; seed += 1; continue; }
                if (quota == null) break;
                pages = new ArrayList<>();
                List<String> body = t.subList(1, t.size());
                if (own) {
                    int at = 0; boolean ok = true;
                    for (int i = 0; i < quota.length; i++) {
                        int n = rows[i] - (i == 0 ? 1 : 0), got = 0;
                        for (String l : body.subList(at, at + n)) got += count(l);
                        if (got < quota[i]) { rows[i] += 2; ok = false; }
                        pages.add(body.subList(at, at + n)); at += n;
                    }
                    if (!ok) pages = null;
                } else {
                    int got = 0; for (String l : body) got += count(l);
                    if (got < total) { lines += 10; pages = null; } else pages.add(body);
                }
            }
            if (quota == null) { for (String l : t) out.println(l); continue; }
            StringBuilder s = new StringBuilder(j[0] + "\t" + j[1] + "\t" + failed + "\t" + start);
            String full = null;
            for (int i = 0; i < pages.size(); i++) {
                int left = own ? quota[i] : total; List<String> kept = new ArrayList<>();
                for (String l : pages.get(i)) {
                    if (left == 0) break;
                    String[] w = l.split(" ");
                    if (w.length <= left && w.length >= 6) full = l;
                    int n = Math.min(left, w.length); left -= n;
                    kept.addAll(Arrays.asList(w).subList(0, n));
                }
                s.append("\t").append(String.join(" ", kept));
            }
            if (full != null) last.put(key, full); else last.putIfAbsent(key, start);
            out.println(s);
        }
        out.close();
    }
}
"""


def build(dl, work, java):
    src = work / "src"
    shutil.copytree(dl / "timm_gen/repo/source/src/main/java", src)
    gen = src / "de/voynich/text/SelfCitationTextGenerator.java"
    s = gen.read_text(encoding="utf-8")
    assert s.count("config.pageLength") == 2
    gen.write_text(s.replace("config.pageLength", "Batches.pageLength(i, config.pageLength)"), encoding="utf-8")
    (src / "de/voynich/text/Batches.java").write_text(DRIVER, encoding="utf-8")
    subprocess.run([java / "javac", "-nowarn", "-encoding", "utf-8", "-d", work / "classes", *map(str, sorted(src.rglob("*.java")))],
                   check=True, cwd=work, capture_output=True)
    (work / "generate").mkdir()
    shutil.copy(dl / "timm_gen/repo/source/src/main/resources/conf.properties", work / "conf.properties")


def run(jobs, work, java, name):
    (work / f"{name}.tsv").write_text("".join("\t".join(map(str, j)) + "\n" for j in jobs), encoding="utf-8")
    subprocess.run([java / "java", "-Xmx1g", "-XX:+UseSerialGC", "-cp", work / "classes", "de.voynich.text.Batches", f"{name}.tsv", f"{name}.out"],
                   check=True, cwd=work, capture_output=True)
    return (work / f"{name}.out").read_text(encoding="utf-8").splitlines()


def seed(*key):
    return int(hashlib.sha256(" ".join(map(str, ("t457", *key))).encode()).hexdigest()[:8], 16) % 2_000_000_000 + 1


def groups(keys):
    out = {}
    for i, k in enumerate(keys):
        out.setdefault(k, []).append(i)
    return out


def layout(P, arm, s):
    """Batches of one arm in writing order: (writer, page numbers)."""
    n = len(P.folios)
    if arm == "C":
        return [("one", list(range(n)))]
    if arm == "L":
        return [(k, v) for k, v in groups(P.labels["hand x section"]).items()]
    own = [(k[1], v) for k, v in groups(P.batch).items()]
    if arm != "DX":
        return own
    random.Random(f"t457 DX {s}").shuffle(own)
    out, at = [], 0
    for hand, v in own:
        out.append((hand, list(range(at, at + len(v)))))
        at += len(v)
    return out


def jobs(P, arm, s):
    out, met = [], set()
    for b, (writer, pages) in enumerate(layout(P, arm, s)):
        start = MODEL if arm in "CQL" or writer not in met else ""
        if arm == "V":
            plain = [l for i in pages for l in P.lines[P.folios[i]] if len(l) >= 8 and all(re.fullmatch("[a-z]+", w) for w in l)]
            start = " ".join(plain[0]) if plain else MODEL
        met.add(writer)
        out.append((f"{arm}{s}", b, writer.replace(" ", "_"), seed(arm, s, b), "random" if arm == "N" else "page", start,
                    ",".join(str(P.size[i]) for i in pages), 0 if arm == "U" else 1))
    return out


def texts(P, rows, arm, s):
    """Words of each manuscript page from the driver's rows for one run."""
    page, failed, starts = [None] * len(P.folios), 0, []
    for (_, nums), row in zip(layout(P, arm, s), rows, strict=True):
        _, _, f, start, *body = row.split("\t")
        failed += int(f)
        starts.append(start)
        if arm == "U":
            it = iter(body[0].split())
            body = [" ".join(next(it) for _ in range(P.size[i])) for i in nums]
        for i, t in zip(nums, body, strict=True):
            page[i] = t.split()
    return P.pour(page), failed, starts


def main():
    ap = argparse.ArgumentParser()
    for a in ("scripts", "dl", "out", "work"):
        ap.add_argument(a, type=Path)
    ap.add_argument("arms", nargs="*", default=ARMS)
    ap.add_argument("--java", type=Path, default=Path("/opt/homebrew/opt/openjdk/bin"))
    a = ap.parse_args()
    sys.path.insert(0, str(a.scripts))
    import t457_topics as T
    P = T.Pages(a.dl / "t457_topic/repo")
    build(a.dl, a.work, a.java)
    raw = ("raw", 0, "x", 19, "page", MODEL, "raw", 0)
    other = ("warm", 0, "x", 7, "random", MODEL, "90,40,300", 1)
    ship = [l for l in (a.dl / "timm_gen/repo/executable/generate/generated_text.txt").read_text(encoding="utf-8").splitlines()
            if l and not l.startswith("#")]
    alone, after = run([raw], a.work, a.java, "c2a"), run([other, raw], a.work, a.java, "c2b")[1:]
    log = {"C2": {"lines": len(ship), "alone": alone == ship, "after_another_job": after == ship, "pass": alone == ship == after}}
    print(json.dumps(log), flush=True)
    if log["C2"]["pass"]:
        for arm in a.arms:
            per = [jobs(P, arm, s) for s in SEEDS]
            rows = iter(run(sum(per, []), a.work, a.java, arm))
            log[arm] = {"batches": len(per[0]), "restarts_after_error": 0, "sha256": []}
            (a.work / arm).mkdir()
            for s, js in zip(SEEDS, per):
                text, failed, starts = texts(P, [next(rows) for _ in js], arm, s)
                body = T.jsonl(text)
                log[arm]["restarts_after_error"] += failed
                log[arm]["sha256"].append(T.sha(body))
                if s == 0:
                    log[arm]["seed0_starts"] = starts
                (a.work / arm / f"{s}.json").write_text(json.dumps(text))
                if s < (3 if arm == "D" else 1):
                    (a.out / f"{arm}_seed{s}.lines.jsonl").write_text(body)
            print(arm, {k: v for k, v in log[arm].items() if k in ("batches", "restarts_after_error")}, flush=True)
            (a.out / f"generated_{arm}.json").write_text(json.dumps({"C2": log["C2"], **log[arm]}, indent=1) + "\n")


main()
