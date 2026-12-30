"""How far the result near 1,000 depends on who is drawn and on the search.

A group has 1,000 adults: as many women as the women's room (plan, 2.0 m) seats, and men in the larger room, 4.9 m wide, sitting between each other's
legs with bodies touching. For each of 15 groups the program looks for the shortest larger room (steps of 0.1 m) that seats all the men, with the same
people in 10 different orders. The search itself is fixed for a given order, so the order is what changes from one search to the next.
Also: the same with the people sorted by size, which a person placing them could do. Writes: spread.json"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import simulate as s, nested as n
G, O, MEN = 15, 10, 881
END = np.array([[9., 9., 9., 99.]])
def seats(q, L): return len(n.fill(np.r_[q, END], L, 4.9, 0.0, "under"))
def need(q):
    lo, hi = 34.0, 41.0
    assert seats(q, hi) == len(q)
    while hi - lo > .11:                                     # bisection, then a walk down for the last steps
        m = round((lo + hi) / 2, 1)
        if seats(q, m) == len(q): hi = m
        else: lo = m
    return hi
def job(a):
    g, o = a; q = s.people(np.random.default_rng([s.SEED, 51, g]), MEN, "M")
    if o == "size": q = q[np.lexsort((q[:, 0], q[:, 1]))]
    elif o == "depth": q = q[np.argsort(q[:, 3])]
    else: q = q[np.random.default_rng([s.SEED, 52, g, o]).permutation(MEN)]
    return a, need(q)
if __name__ == "__main__":
    J = [(g, o) for g in range(G) for o in list(range(O)) + ["size", "depth"]]
    with Pool(os.cpu_count()) as p: R = dict(p.imap_unordered(job, J, chunksize=2))
    M = np.array([[R[g, o] for o in range(O)] for g in range(G)]); ms_w = M.var(axis=1, ddof=1).mean(); ms_b = M.mean(axis=1).var(ddof=1)
    out = dict(men=MEN, median=float(np.median(M)), min=float(M.min()), max=float(M.max()), sd_between_orders=round(float(ms_w ** .5), 3),
               sd_between_groups=round(float(max(ms_b - ms_w / O, 0) ** .5), 3), best_of_10_median=float(np.median(M.min(axis=1))), best_of_10_min=float(M.min()),
               sorted_by_breadth=[float(np.median([R[g, "size"] for g in range(G)])), min(R[g, "size"] for g in range(G)), max(R[g, "size"] for g in range(G))],
               sorted_by_thigh=[float(np.median([R[g, "depth"] for g in range(G)])), min(R[g, "depth"] for g in range(G)), max(R[g, "depth"] for g in range(G))], each=M.tolist())
    json.dump(out, open("spread.json", "w"), indent=1); print({k: v for k, v in out.items() if k != "each"})
