"""Shortest Path Blitz: fastest exact solver.

Reads one case and writes one answer per query: the least total weight of a
directed path from s to t, or -1 when t cannot be reached from s.

Grading channel (per RULES.txt): the case is the single file in /input and the
answers go to /output/<id>.out. Standard input/output are not used by the
grader, so this program reads /input when it exists and only falls back to
stdin/stdout when run outside the grader (handy for local checks).

Method: one Dijkstra run per distinct query source, with the heap, exact
integer weights (paths can pass 2**53, so no floats anywhere), and an early
stop as soon as every target asked from that source is settled. Sources with
no outgoing edges, and cases with no edges at all, are answered without any
search. Repeated (s, t) pairs share one answer.

Speed notes: a single bulk parse of the whole input with map(int, ...);
adjacency as plain lists of (neighbour, weight) tuples; distances kept in one
reused list with a per-source stamp array so nothing of size N is rebuilt or
cleared per source; heap push/pop bound to locals inside the hot loop.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62  # larger than any path: (N - 1) * 10**12 < 2.5e16


def read_case():
    """Return (case_id, raw_bytes). case_id is None outside the grader."""
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    names = [nm for nm in names if nm.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            return name[:-3], fh.read()
    return None, sys.stdin.buffer.read()


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    pos = 3
    for _ in range(m):
        u = nums[pos]
        v = nums[pos + 1]
        w = nums[pos + 2]
        pos += 3
        adj[u].append((v, w))

    # Group queries by source; within a source, group by target so a
    # repeated (s, t) pair is answered once.
    by_source = {}
    for qi in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        tgt = by_source.get(s)
        if tgt is None:
            by_source[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    ans = [-1] * q
    if m == 0:
        # No edges: only s == t is reachable, at cost 0.
        for s, tgt in by_source.items():
            lst = tgt.get(s)
            if lst is not None:
                for qi in lst:
                    ans[qi] = 0
        return ans

    dist = [INF] * n
    seen = [0] * n
    want = [0] * n  # want[v] == stamp  <=>  v is a target of this source
    stamp = 0
    for s, tgt in by_source.items():
        # A source with no outgoing edges reaches only itself.
        if not adj[s]:
            lst = tgt.get(s)
            if lst is not None:
                for qi in lst:
                    ans[qi] = 0
            continue
        # Every query from this source asks for the source itself.
        if len(tgt) == 1 and s in tgt:
            for qi in tgt[s]:
                ans[qi] = 0
            continue
        stamp += 1
        for t in tgt:
            want[t] = stamp
        dist[s] = 0
        seen[s] = stamp
        heap = [(0, s)]
        push = heappush
        pop = heappop
        left = len(tgt)
        while heap:
            du, u = pop(heap)
            if du != dist[u]:
                continue
            if want[u] == stamp:
                for qi in tgt[u]:
                    ans[qi] = du
                left -= 1
                if left == 0:
                    break
            for v, w in adj[u]:
                nd = du + w
                if seen[v] != stamp:
                    seen[v] = stamp
                    dist[v] = nd
                    push(heap, (nd, v))
                elif nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
    return ans


def main():
    case_id, data = read_case()
    out = "\n".join(str(a) for a in solve(data)) + "\n"
    if case_id is None:
        sys.stdout.write(out)
        return
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", case_id + ".out"), "wb") as fh:
        fh.write(out.encode())


if __name__ == "__main__":
    main()
