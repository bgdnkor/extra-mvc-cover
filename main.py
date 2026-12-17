import os
import sys


def solve_graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        if u != v:
            adj[u] |= 1 << v
            adj[v] |= 1 << u

    alive = (1 << n) - 1
    cover = 0

    # Degree 0/1 reduction
    stack = list(range(n))
    while stack:
        v = stack.pop()
        bv = 1 << v
        if not (alive & bv):
            continue
        m = adj[v] & alive
        d = m.bit_count()
        if d == 0:
            alive &= ~bv
        elif d == 1:
            # take the unique neighbour into the cover
            low = m & -m
            u = low.bit_length() - 1
            cover += 1
            alive &= ~low
            # vertices adjacent to u may now have degree 0/1
            rest = adj[u] & alive
            while rest:
                b = rest & -rest
                rest ^= b
                stack.append(b.bit_length() - 1)
            stack.append(v)

    # Split remaining graph into connected components and solve each
    remaining = alive
    while remaining:
        start = remaining & -remaining
        comp = start
        frontier = start
        remaining ^= start
        while frontier:
            b = frontier & -frontier
            frontier ^= b
            v = b.bit_length() - 1
            nb = adj[v] & remaining
            remaining ^= nb
            comp |= nb
            frontier |= nb

        verts = []
        x = comp
        while x:
            b = x & -x
            x ^= b
            verts.append(b.bit_length() - 1)
        k = len(verts)
        if k <= 1:
            continue

        # Build complement graph on component vertices
        full = (1 << k) - 1
        cadj = [0] * k
        for i, vi in enumerate(verts):
            m = adj[vi] & comp
            cm = 0
            # map component mask to local mask, excluding self and neighbours
            for j, vj in enumerate(verts):
                if j != i and not (m & (1 << vj)):
                    cm |= 1 << j
            cadj[i] = cm

        # Maximum clique in complement = maximum independent set
        best = 0

        # Greedy clique lower bound
        cg = 0
        cgP = full
        while cgP:
            x = cgP
            bv = 0
            bd = -1
            while x:
                b = x & -x
                x ^= b
                v = b.bit_length() - 1
                d = (cadj[v] & cgP).bit_count()
                if d > bd:
                    bd = d
                    bv = b
            cg += 1
            cgP &= cadj[bv.bit_length() - 1]
        best = cg

        def expand(P, size):
            nonlocal best
            if not P:
                if size > best:
                    best = size
                return
            items = []
            ap = items.append
            color = 0
            uncolored = P
            while uncolored:
                color += 1
                avail = uncolored
                while avail:
                    b = avail & -avail
                    v = b.bit_length() - 1
                    ap((color << 6) | v)
                    uncolored ^= b
                    avail &= ~cadj[v]
                    avail ^= b
            for item in reversed(items):
                if size + (item >> 6) <= best:
                    return
                v = item & 63
                expand(P & cadj[v], size + 1)
                P ^= 1 << v

        expand(full, 0)
        cover += k - best

    return cover


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        for fn in files:
            gid = fn[:-3]
            with open(os.path.join(in_dir, fn), "rb") as f:
                data = list(map(int, f.read().split()))
            if not data:
                out = ""
            else:
                it = iter(data)
                t = next(it)
                results = []
                for _ in range(t):
                    n = next(it)
                    m = next(it)
                    edges = []
                    for _ in range(m):
                        u = next(it)
                        v = next(it)
                        edges.append((u, v))
                    results.append(str(solve_graph(n, edges)))
                out = "\n".join(results) + "\n"
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, gid + ".out"), "w") as f:
                f.write(out)
    else:
        data = list(map(int, sys.stdin.buffer.read().split()))
        if data:
            it = iter(data)
            t = next(it)
            out = []
            for _ in range(t):
                n = next(it)
                m = next(it)
                edges = [(next(it), next(it)) for _ in range(m)]
                out.append(str(solve_graph(n, edges)))
            sys.stdout.write("\n".join(out) + "\n")
    os._exit(0)


if __name__ == "__main__":
    main()
