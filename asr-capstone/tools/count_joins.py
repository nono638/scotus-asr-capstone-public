"""(21 Nov 2026) How often does harmonise.join_compounds join two separate written words, and does the joined word
end up inside a counted error? Reference side and engine side.
Run from asr-capstone: python tools/count_joins.py"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, "tools")
import lineup
from lineup import normalize_tokens

def pieces(post_tokens, pre_tokens, pre_src):
    """For each post-join token, the list of source words its pieces came from."""
    out, j = [], 0
    for t in post_tokens:
        acc, srcs = "", []
        while acc != t:
            acc += pre_tokens[j]; srcs.append(pre_src[j]); j += 1
            if len(acc) > len(t): raise ValueError((t, acc))
        out.append(srcs)
    return out

def one(job):
    lined = lineup.load(job)
    res = Counter(); ex = Counter()
    first = True
    for name, (tr, refw, al, words) in lined.items():
        bad_ref, bad_hyp = set(), set()
        for c in al.chunks:
            if c.kind != "equal":
                bad_ref.update(range(c.ref_start, c.ref_end)); bad_hyp.update(range(c.hyp_start, c.hyp_end))
        sides = [("hyp", al.hypothesis, [w.text for w in words], bad_hyp)]
        if first: sides.append(("ref", al.reference, refw, bad_ref))
        for side, tok, srcwords, bad in sides:
            pre = normalize_tokens(srcwords, "standard", harmonise=True)
            ps = pieces(tok.tokens, pre.tokens, pre.source_index)
            for i, srcs in enumerate(ps):
                if len(set(srcs)) > 1:
                    res[(job["corpus"], side, "joined")] += 1
                    if i in bad:
                        res[(job["corpus"], side, "joined_in_error")] += 1
                        ex[(side, " ".join(srcwords[s] for s in sorted(set(srcs))).lower(), tok.tokens[i])] += 1
            res[(job["corpus"], side, "tokens")] += len(tok.tokens)
            res[(job["corpus"], side, "in_error")] += len(bad & set(range(len(tok.tokens))))
        first = False
    return res, ex

if __name__ == "__main__":
    jobs = [j for c in ("scotus", "coraal", "earnings22", "edacc") for j in lineup.recordings(c)]
    tot, ex = Counter(), Counter()
    with ProcessPoolExecutor(8) as pool:
        for r, e in pool.map(one, jobs, chunksize=2):
            tot.update(r); ex.update(e)
    for c in ("scotus", "coraal", "earnings22", "edacc"):
        for side in ("ref", "hyp"):
            t = tot[(c, side, "tokens")]; j = tot[(c, side, "joined")]; je = tot[(c, side, "joined_in_error")]; e = tot[(c, side, "in_error")]
            print(f"{c:10s} {side}: tokens {t:>9,}  cross-word joins {j:>7,}  of them inside an error {je:>6,}  ({100*je/max(e,1):.2f}% of {e:,} tokens in errors)")
    print("\nCommonest joins inside an error:")
    for (side, src, t), n in ex.most_common(45):
        print(f"  {n:5d} {side} '{src}' -> {t}")
