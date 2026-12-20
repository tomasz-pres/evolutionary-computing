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

| Method | TSPA | TSPB |
|---|---|---|
| Weighted (greedy cycle, 1:2) | 73191.4 (72049 – 75212) | 55667.6 (52099 – 62556) |
| Steepest, edges, greedy start | 72811.3 (71925 – 74680) | 54861.7 (52096 – 62039) |
| Greedy, edges, random start | 76146.8 (73779 – 78842) | 52940.4 (49873 – 56263) |
| Steepest, edges, random start | 76237.3 (73654 – 79812) | 52575.6 (50132 – 55820) |
| List of moves, steepest, edges, random start | 76216.1 (73643 – 79812) | 52544.1 (50148 – 55820) |
| MSLS | 73613.6 (73010 – 74057) | 50140.2 (49661 – 50433) |
| ILS | 71607.3 (**71484** – 71998) | **48255.4** (**48150** – 48557) |
| LNS, 3-5 subpaths, with LS | 71693.1 (71666 – 71724) | 48859.8 (48210 – 51178) |
| LNS, 3-5 subpaths, without LS | 71704.8 (71579 – 71728) | 48685.1 (48214 – 49916) |
| <u>HEA, operator 1, with LS</u> | **71594.6** (**71484** – 71818) | 48411.4 (48180 – 48594) |
| <u>HEA, operator 2, with LS</u> | 72555.6 (72123 – 73039) | 48812.5 (48221 – 49558) |
| <u>HEA, operator 2, without LS</u> | 72726.1 (72187 – 73287) | 49105.1 (48733 – 49678) |
| <u>HEA, operator 2 + 20% random removal, with LS</u> | 71777.6 (71619 – 72217) | 48556.7 (48195 – 49073) |
| <u>HEA, operator 2 + 20% random removal, without LS</u> | 71829.2 (71619 – 72557) | 48622.6 (48237 – 49076) |

### Running time [ms] per run

| Method | TSPA | TSPB |
|---|---|---|
| <u>HEA, operator 1, with LS</u> | 712.7 (**712.7** – 712.8) | 691.6 (691.6 – 691.7) |
| <u>HEA, operator 2, with LS</u> | 712.7 (712.7 – 712.8) | 691.6 (**691.6** – 691.7) |
| <u>HEA, operator 2, without LS</u> | **712.7** (**712.7** – 712.8) | **691.6** (691.6 – 691.6) |
| <u>HEA, operator 2 + 20% random removal, with LS</u> | 712.8 (712.7 – 712.8) | 691.6 (691.6 – 691.7) |
| <u>HEA, operator 2 + 20% random removal, without LS</u> | 712.7 (712.7 – 712.8) | 691.6 (691.6 – 691.7) |

### Number of iterations of the main loop (offspring)

| Method | TSPA | TSPB |
|---|---|---|
| <u>HEA, operator 1, with LS</u> | 5454.6 (4465 – 6282) | 5324.9 (3531 – 6090) |
| <u>HEA, operator 2, with LS</u> | 5715.6 (5149 – 6138) | 5464.9 (4276 – 6074) |
| <u>HEA, operator 2, without LS</u> | 11997.6 (10572 – 14630) | 10845.3 (8901 – 13857) |
| <u>HEA, operator 2 + 20% random removal, with LS</u> | 4189.1 (3702 – 4410) | 4029.2 (3746 – 4189) |
| <u>HEA, operator 2 + 20% random removal, without LS</u> | 6974.0 (6549 – 7281) | 6794.3 (6372 – 7188) |

## Best solutions

Color of a node = its cost (bigger, outlined dots are the selected nodes).

### TSPA

![](TSPA_best_grid.png)

TSPA, HEA, operator 1, with LS: 71484

```
[129, 104, 171, 2, 189, 187, 30, 141, 87, 102, 185, 45, 73, 135, 114, 181, 192, 158, 58, 84, 134, 72, 176, 150, 106, 113, 89, 42, 151, 182, 57, 64, 107, 88, 78, 193, 153, 170, 146, 159, 130, 47, 147, 101, 29, 178, 184, 136, 186, 164, 1, 169, 3, 50, 93, 85, 174, 8, 54, 9, 33, 131, 36, 177, 52, 179, 53, 140, 144, 67, 16, 51, 35, 156, 28, 180, 132, 76, 4, 71, 157, 91, 80, 48, 31, 60, 116, 149, 63, 168, 49, 108, 152, 100, 123, 83, 160, 97, 127, 69]
```

TSPA, HEA, operator 2, with LS: 72123

```
[178, 184, 136, 186, 164, 8, 54, 9, 33, 52, 144, 67, 16, 51, 35, 185, 102, 28, 180, 132, 76, 4, 71, 157, 91, 80, 48, 31, 60, 108, 152, 100, 90, 123, 83, 160, 49, 149, 116, 63, 168, 97, 127, 69, 171, 2, 189, 187, 30, 141, 87, 98, 25, 114, 181, 135, 73, 45, 140, 53, 179, 177, 36, 131, 134, 84, 58, 192, 158, 138, 182, 57, 64, 88, 78, 193, 153, 170, 146, 159, 130, 107, 113, 89, 42, 151, 106, 150, 176, 174, 85, 1, 169, 3, 50, 93, 47, 147, 101, 29]
```

TSPA, HEA, operator 2, without LS: 72187

```
[168, 97, 127, 69, 92, 171, 2, 189, 187, 30, 141, 87, 98, 25, 114, 181, 135, 73, 45, 140, 53, 179, 177, 36, 131, 84, 58, 192, 158, 134, 72, 176, 174, 150, 106, 113, 89, 42, 151, 182, 57, 64, 107, 88, 78, 193, 153, 170, 146, 159, 130, 47, 93, 50, 3, 169, 1, 178, 101, 29, 163, 136, 186, 164, 142, 8, 54, 9, 33, 52, 144, 67, 51, 16, 35, 185, 102, 28, 180, 160, 83, 123, 90, 132, 76, 4, 71, 157, 91, 80, 48, 31, 60, 108, 152, 49, 11, 63, 149, 116]
```

TSPA, HEA, operator 2 + 20% random removal, with LS: 71619

```
[152, 108, 49, 11, 168, 63, 149, 116, 60, 31, 48, 80, 91, 157, 71, 4, 76, 132, 180, 28, 156, 35, 51, 16, 67, 144, 140, 53, 179, 52, 177, 36, 131, 33, 9, 54, 8, 174, 85, 93, 50, 3, 169, 1, 164, 186, 136, 184, 178, 29, 101, 147, 47, 130, 159, 146, 170, 153, 193, 78, 88, 107, 64, 57, 182, 151, 42, 89, 113, 106, 150, 176, 72, 134, 84, 58, 158, 192, 181, 114, 135, 73, 45, 185, 102, 87, 141, 30, 187, 189, 2, 171, 92, 69, 127, 97, 160, 83, 123, 100]
```

TSPA, HEA, operator 2 + 20% random removal, without LS: 71619

```
[16, 67, 144, 140, 53, 179, 52, 177, 36, 131, 33, 9, 54, 8, 174, 85, 93, 50, 3, 169, 1, 164, 186, 136, 184, 178, 29, 101, 147, 47, 130, 159, 146, 170, 153, 193, 78, 88, 107, 64, 57, 182, 151, 42, 89, 113, 106, 150, 176, 72, 134, 84, 58, 158, 192, 181, 114, 135, 73, 45, 185, 102, 87, 141, 30, 187, 189, 2, 171, 92, 69, 127, 97, 160, 83, 123, 100, 152, 108, 49, 11, 168, 63, 149, 116, 60, 31, 48, 80, 91, 157, 71, 4, 76, 132, 180, 28, 156, 35, 51]
```

### TSPB

![](TSPB_best_grid.png)

TSPB, HEA, operator 1, with LS: 48180

```
[42, 147, 116, 37, 146, 13, 149, 28, 145, 158, 177, 125, 170, 115, 180, 6, 29, 132, 197, 36, 175, 134, 45, 157, 60, 40, 71, 155, 97, 154, 140, 47, 38, 21, 30, 183, 69, 160, 172, 136, 133, 120, 8, 117, 72, 46, 86, 184, 3, 151, 27, 66, 67, 24, 34, 152, 181, 167, 73, 59, 85, 51, 82, 87, 179, 88, 99, 171, 74, 20, 2, 14, 153, 90, 129, 127, 80, 192, 162, 54, 78, 10, 114, 196, 61, 105, 94, 81, 187, 70, 190, 104, 76, 185, 57, 89, 48, 96, 198, 121]
```

TSPB, HEA, operator 2, with LS: 48221

```
[157, 45, 134, 175, 62, 36, 197, 6, 29, 132, 103, 178, 65, 145, 28, 149, 13, 146, 37, 116, 147, 42, 121, 198, 96, 48, 156, 89, 57, 185, 76, 162, 192, 54, 187, 70, 190, 81, 94, 105, 61, 196, 114, 10, 90, 129, 127, 80, 182, 153, 14, 2, 20, 74, 17, 171, 99, 88, 179, 87, 82, 51, 85, 59, 73, 167, 181, 152, 34, 24, 67, 66, 27, 151, 3, 184, 46, 72, 120, 133, 136, 172, 160, 69, 183, 30, 21, 38, 47, 140, 154, 26, 125, 177, 170, 115, 155, 71, 40, 60]
```

TSPB, HEA, operator 2, without LS: 48733

```
[183, 30, 21, 38, 47, 140, 154, 97, 115, 170, 125, 177, 158, 149, 28, 145, 65, 178, 103, 132, 29, 6, 197, 36, 62, 175, 134, 45, 157, 60, 71, 155, 40, 64, 85, 59, 73, 167, 51, 82, 87, 179, 181, 152, 34, 24, 67, 99, 171, 17, 74, 20, 2, 14, 153, 90, 129, 127, 80, 192, 162, 54, 78, 10, 114, 196, 61, 105, 94, 81, 169, 187, 70, 190, 104, 76, 185, 57, 89, 156, 72, 46, 184, 3, 151, 122, 117, 8, 160, 69, 172, 136, 133, 120, 48, 96, 198, 121, 130, 191]
```

TSPB, HEA, operator 2 + 20% random removal, with LS: 48195

```
[155, 97, 154, 140, 47, 38, 21, 30, 183, 69, 160, 172, 136, 133, 120, 8, 117, 72, 46, 184, 3, 151, 27, 66, 67, 24, 34, 152, 181, 167, 73, 59, 85, 51, 82, 87, 179, 88, 99, 171, 17, 74, 20, 2, 14, 153, 90, 129, 80, 127, 10, 114, 196, 61, 105, 94, 81, 190, 70, 187, 54, 192, 162, 76, 185, 57, 89, 156, 48, 96, 198, 121, 42, 147, 116, 37, 146, 13, 149, 28, 145, 158, 177, 125, 170, 115, 180, 6, 29, 132, 197, 36, 62, 175, 134, 45, 157, 60, 40, 71]
```

TSPB, HEA, operator 2 + 20% random removal, without LS: 48237

```
[89, 57, 185, 76, 162, 192, 54, 187, 70, 190, 81, 94, 105, 61, 196, 114, 10, 90, 129, 127, 80, 182, 153, 14, 2, 20, 74, 17, 171, 99, 67, 24, 34, 152, 181, 179, 87, 82, 51, 85, 59, 73, 167, 98, 151, 3, 184, 46, 72, 117, 8, 120, 133, 136, 172, 160, 69, 189, 183, 30, 21, 38, 47, 140, 154, 97, 155, 71, 40, 60, 157, 45, 134, 175, 62, 36, 197, 132, 29, 6, 180, 115, 170, 125, 177, 158, 145, 28, 149, 13, 146, 37, 116, 147, 42, 121, 198, 96, 48, 156]
```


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
