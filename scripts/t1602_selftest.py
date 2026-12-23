"""T1602 classifier and feature checks on made-up input."""
from t1602_lib import balanced, features, predict, words

assert words("<%>cthol.sho,so<->che{c'y}d[a:o].@152;eo<$>") == [
    ["cth", "o", "l"], ["sh", "o"], ["s", "o"], ["ch", "e", "c", "y", "d", "a"], ["@152;", "e", "o"]]
# 10 pairs: one ed, one eo, one so, one cth word
got = features([["cth", "e", "d"], ["s", "o"], ["sh", "o"], ["e", "o"], ["a"] * 6])
assert got == [100.0, 100.0, 100.0, 100.0], got

labels = ["a", "b"] * 4
quires = ["q1", "q1", "q2", "q2", "q3", "q3", "q4", "q4"]
apart = [[0.0, 1.0] if k == "a" else [5.0, 1.0] for k in labels]
assert predict(apart, labels, quires) == labels
# a class held in one quire has no centroid when that quire is left out
one = ["b", "b", "a", "a", "a", "a"]
pred = predict([[1.0], [1.0], [0.0], [0.0], [0.0], [0.0]], one, ["m", "m", "x", "x", "y", "y"])
assert pred == ["a"] * 6 and balanced(one, pred) == 0.5, pred
print("selftest ok")
