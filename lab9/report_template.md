# Evolutionary Computation - Assignment 9 (hybrid evolutionary algorithm)

Authors:
1. Name: Tomasz Preś  Index number: 160305
2. Name: Marek Olejniczak  Index number: 160303

## Problem

We are given three columns of integers with a row for each node. The first two columns contain x
and y coordinates of the node positions in a plane. The third column contains node costs. The goal is
to select exactly 50% of the nodes (if the number of nodes is odd we round the number of nodes to
be selected up) and form a Hamiltonian cycle (closed path) through this set of nodes such that the
sum of the total length of the path plus the total cost of the selected nodes is minimized.

The distances between nodes are calculated as Euclidean distances rounded mathematically to
integer values. The distance matrix is calculated just after reading an instance and then only
the distance matrix (no nodes coordinates) is accessed by the optimization methods.

## Algorithms (pseudocode)

Local search (LS): steepest local search with the list of improving moves from assignment 5
(inter-route node exchange + intra-route two-edges exchange).

### Hybrid evolutionary algorithm (HEA)

```
P ← ∅
while |P| < 20:
    x ← LS(random solution)
    if no solution in P has value f(x): add x to P

repeat until time limit (average time of MSLS on this instance):
    a, b ← two different solutions from P, uniform probability
    y ← recombine(a, b)
    y ← LS(y)                                 (only in the versions with LS)
    w ← worst solution in P
    if f(y) < f(w) and no solution in P has value f(y):
        replace w by y
return best solution in P
```

Steady state: one offspring per iteration. Copies are detected by the objective value.

### Operator 1: common subpaths + random nodes

```
recombine1(a, b):
    parts ← ∅
    go along a:
        skip nodes not in b
        if node v and the previous node u are both in b and edge (u, v) is in b (any direction):
            append v to the last part
        else:
            start a new part [v]
    while total length of parts < K:
        add a new part [u], u random node not in any part
    shuffle parts
    reverse each part with probability 1/2
    return concatenation of parts
```

Common edges make common subpaths, common nodes without a common edge are single-node parts. The
connection between parts (order and connected end) is random.

### Operator 2: one parent minus nodes not in the other, repaired

```
recombine2(a, b):
    y ← a without the nodes that are not in b              (order and direction of a kept)
    [diversified version: also remove each other node with probability 20%]
    y ← repair(y)                                          (weighted 2-regret from LNS, assignment 7)
    return y
```

Operator 2 as described converged too early (offspring almost equal to the parents, population full of
very similar solutions), so we added the diversified version: with 20% of the kept nodes removed at
random it works like a small LNS destroy and the population does not get stuck. 10%, 20% and 30% were
tested on 3 runs with a different seed, 20% was the best on average.

Each version run 20 times on each instance. Time limit = average running time of MSLS from assignment 6
(TSPA 712.7 ms, TSPB 691.6 ms), the same as for ILS and LNS. C++ (g++ -O2).

## Results

Cells: average (min – max). Bold = best average and best minimum in the column, underlined = methods
from the current assignment.

### Objective function

Best constructive heuristic and best local search versions from assignments 2, 3 and 5 (200 runs),
MSLS and ILS from assignment 6, best LNS versions from assignment 7, HEA (20 runs).

{{OBJ_TABLE}}

### Running time [ms] per run

{{TIME_TABLE}}

### Number of iterations of the main loop (offspring)

{{ITERS_TABLE}}

## Best solutions

Color of a node = its cost (bigger, outlined dots are the selected nodes).

{{GRIDS}}

## Checker

Yes, the best solutions were checked with the solution checker (in C++ and independently in Python from
the coordinates), values are the same.

## Code

hea.cpp (C++, standard library only). Link: https://github.com/tomasz-pres/evolutionary-computing.git

## Conclusions

- operator 1 with LS is the best HEA version: TSPA 71595 (ILS 71607, best LNS 71693), TSPB 48411 (ILS
  48255, best LNS 48685). On TSPA it is the best method so far (tiny difference to ILS), on TSPB ILS
  is still better
- operator 1 keeps only what both parents agree on (common nodes and subpaths) and makes the rest
  random, so the offspring is new enough and LS finds good solutions near the common part (this is the
  global convexity from assignment 8)
- operator 2 as described converges too early: TSPA 72556, TSPB 48813 with LS, worse than LNS. With
  the extra 20% random removal it is much better (TSPA 71778, TSPB 48557)
- LS after operator 2 helps only a little (as in LNS): the repair heuristic already gives good
  solutions, without LS there are ~1.7-2x more iterations
- all HEA versions are much better than MSLS (73614 / 50140)
