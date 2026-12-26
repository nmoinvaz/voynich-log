"""Join the editorial decisions to the saved citations and verbatim source text."""

import csv
import sys

from t1829_check import FIELDS, ROOT, sources


# Each entry gives the citation column, inclusive sentence bounds and editorial decision.
# Bounds are one-based and include initials, closing punctuation and emphasis marks.
REVIEWS = {
    (39, 684): (400, 689, "unclear",
        "F466 replaces the bootstrap. This sentence reports what happens when a quire "
        "is left out. F466 gives no replacement for the cited quire comparison."),
    (44, 504): (465, 509, "unclear",
        "F688 changes the Sworn Book result for item 2. It gives no revised result "
        "for the copying generator cited here."),
    (47, 521): (401, 526, "unclear",
        "F391 revises line-end deficits. It supplies no revised percentages for the "
        "three swaps in this sentence."),
    (47, 1338): (1243, 1343, "unclear",
        "F196 compares fullness with neighboring lines. The sentence compares ending "
        "rates by word count. The preceding sentence already gives the fullness result."),
    (47, 1505): (1345, 1516, "keep",
        "The sentence names F391 among the corrections and leaves the proposal unconfirmed."),
    (49, 570): (439, 575, "unclear",
        "F691 corrects which marks follow aii. It gives no replacement for the plume "
        "ratios or the abbreviation assessment."),
    (49, 889): (750, 894, "unclear",
        "The citation concerns the plume near line openings. F691 revises a rare "
        "mark at line ends and gives no revised opening rate."),
    (73, 165): (30, 170, "unclear",
        "F688 changes the count for item 2. This sentence reports items 4, 6 and 8 "
        "on a different subset of texts."),
    (73, 223): (172, 233, "unclear",
        "This endpoint of the range supports the panel design. F688 revises a control "
        "result and supplies no change to the stated transcription."),
    (73, 228): (172, 233, "unclear",
        "The other endpoint supports the same methods note. F688 gives no revision "
        "to the statement about planted controls."),
    (351, 15): (1, 151, "unclear",
        "F388 corrects an earlier reading here. The sentence does not acknowledge "
        "F391, which revises deficits but gives no replacement swap percentages."),
    (393, 157): (1, 218, "keep",
        "The entry explicitly corrects F055 and gives the revised conclusion for B."),
    (402, 29): (1, 126, "keep",
        "The entry names F544 and restricts the exclusion to habit-free schemes."),
    (435, 102): (1, 117, "keep",
        "The entry names F613 and explicitly identifies the misreading of F608."),
    (435, 179): (119, 184, "update",
        "The four misses describe the earlier setup. F617 flags the deck difference "
        "and F628 reports the result after matching the deck.",
        "A's excess word types came from the deck setup. With B's concentrated deck, "
        "A had a median of 2 misses on both plaintexts (F617, F628)."),
    (435, 295): (186, 300, "unclear",
        "F617 corrects the priority claim. This sentence makes no priority claim "
        "and F617 gives no revised miss count for T544."),
    (450, 251): (1, 258, "unclear",
        "F648 revises the explanation for T565's lower type count. This sentence "
        "reports T572's measurements. The following sentence handles the correction."),
    (450, 485): (260, 500, "keep",
        "The sentence names F648 and explains the corrected attribution of the lower count."),
    (453, 326): (1, 333, "update",
        "Qualify the split-share comparison only. F664 limits the match to full size "
        "and gives a comparison at equal smaller word counts.",
        "For T581 B, split share was 41.9% against 41.2% at full size. "
        "At 4,000 words it was 6.6% against 19.3% (F664)."),
    (457, 291): (1, 296, "unclear",
        "The sentence already warns about sample size. F664 gives the smaller-sample "
        "comparison for T581 and no replacement for T590's held-out figures."),
    (477, 86): (1, 107, "keep",
        "The entry explicitly marks F401 corrected and names F691."),
    (496, 304): (216, 309, "update",
        "The sentence leaves T535 open and gives an unqualified result for T580. "
        "F731 reports separate outcomes for both.",
        "The result was mixed. On T580 B the preference for the wrong key was partial. "
        "On T535 B the pinned key scored higher in 17 of 18 cells (F731)."),
    (515, 24933): (24746, 25022, "keep",
        "The sentence names F890 and distinguishes the frozen units from the runs "
        "that already used the other transcription's gaps."),
    (525, 383): (1, 388, "keep",
        "The sentence names F659 and explicitly corrects what the repetition rate measures."),
    (526, 316): (127, 340, "keep",
        "The sentence names F613 and gives the corrected reading across slot classes."),
    (530, 187): (133, 235, "keep",
        "The words 'still covers habit-free schemes only' explicitly retain the "
        "restriction introduced by F544."),
}


def main():
    lines, hits = sources(ROOT)
    if hits.keys() != REVIEWS.keys():
        raise ValueError("review locations differ from the saved report")
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for (line, column), source in hits.items():
        start, end, decision, reason, *wording = REVIEWS[line, column]
        writer.writerow(dict(source, line=line, column=column, sentence_start=start,
                             sentence=lines[line - 1][start - 1:end], decision=decision,
                             reason=reason, replacement=wording[0] if wording else ""))


if __name__ == "__main__":
    main()
