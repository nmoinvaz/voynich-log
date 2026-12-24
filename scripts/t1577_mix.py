"""T1577: own mixing code (standard library only)."""
import random
from collections import Counter

LATIN_FUNCTION = """et in ad est de non qui quae quod ut cum ex ab a e si sed nec ac atque aut vel sive sicut quasi
ne quia quoniam quando ubi donec dum postquam antequam ergo igitur itaque autem enim vero quidem tamen etiam
quoque nunc tunc ibi inde sic ita tam tantum super sub per pro inter contra apud iuxta post ante coram propter
usque supra infra ultra citra absque erga circa secus extra intra trans praeter ego mei mihi me nos nostri nobis
tu tui tibi te vos vestri vobis se sui sibi eum eam id eos eas ea eius eorum earum ei eis ipse ipsa ipsum ille illa
illud illius illi illum illam illo illis hic haec hoc huius huic hunc hanc hii hae iste ista istud quem quam quos
quas quo qua quibus cuius cui quis quid quisque quicquid quicquam quicumque omnis omne omnes omnia omnibus omni
omnem cunctis cuncta cunctus ecce sum es sunt sit sint erit erunt erat erant fuit fuerit esset esse fuerint
meus mea meum mei meo meam tuus tua tuum tuo tuam tui suus sua suum suo suam sui suis suos suas suae
noster nostra vester vestra vestrum vestris vestro non nihil nemo nullus nulla nullum unus una unum duo duos
alius alia aliud alter ibidem idcirco quare quomodo cur ubique semper numquam umquam iam adhuc forte tum nam
at an ne utrum num cumque que""".split()
LATIN_FUNCTION = sorted(set(LATIN_FUNCTION))


def build_vernacular(ids, vwords_by_id, topn):
    """vernacular function words: the topn most frequent word forms of the aligned verses."""
    c = Counter(w for i in ids for w in vwords_by_id.get(i, []))
    return set(w for w, _ in c.most_common(topn))


def mix(ids, lat, vern, lf, vf, f, seed):
    """Return (tokens, stats). lat: per-verse Latin word lists, vern: id -> vernacular word list."""
    rng = random.Random(seed)
    out = []
    ncont = nrep = nfunc = nfunc_kept = 0
    for vid, lw in zip(ids, lat):
        vc = [w for w in vern.get(vid, []) if w not in vf]
        cidx = [k for k, w in enumerate(lw) if w not in lf]
        n, m = len(cidx), len(vc)
        pos = {k: j for j, k in enumerate(cidx)}
        for k, w in enumerate(lw):
            if k in pos:
                ncont += 1
                if m and rng.random() < f:
                    out.append(vc[pos[k] * m // n]); nrep += 1
                else:
                    out.append(w)
            else:
                nfunc += 1; nfunc_kept += 1
                out.append(w)
    return out, dict(content=ncont, replaced=nrep, function=nfunc, share=nrep / ncont)
