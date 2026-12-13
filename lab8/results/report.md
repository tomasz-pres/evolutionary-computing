# Evolutionary Computation - Assignment 8 (global convexity tests)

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

### Local optima

Greedy local search from assignment 3 (inter-route node exchange + intra-route two-edges exchange,
moves browsed in random order, first improving move applied).

```
for r = 1..1000:
    x_r ← greedy LS(random solution)
```

### Similarity measures

```
common_nodes(x, y) = |nodes of x ∩ nodes of y|
common_edges(x, y) = |edges of x ∩ edges of y|        (edges without direction: (a,b) = (b,a))
```

Both are between 0 and 100 (K = 100 nodes and 100 edges in a solution).

### Three versions of similarity

```
best ← x with the smallest f among x_1..x_1000
ils  ← best solution of ILS from assignment 6 (best method so far: TSPA 71484, TSPB 48150)

for each x_r:
    average:      sim_r ← average of sim(x_r, x_q) over all q ≠ r
    best of 1000: sim_r ← sim(x_r, best)               (best itself not included)
    ILS:          sim_r ← sim(x_r, ils)

chart: x-axis f(x_r), y-axis sim_r
correlation ← Pearson correlation coefficient of f(x_r) and sim_r
```

2 instances × 2 measures × 3 versions = 12 charts.

The local optima are generated in C++ (g++ -O2), the similarities, correlations and charts are
computed in Python (numpy, matplotlib).

## Results

### Correlation coefficients

| Instance | Similarity measure | Similarity | Correlation |
|---|---|---|---|
| TSPA | common edges | average to all other local optima | -0.651 |
| TSPA | common edges | to the best of 1000 local optima | -0.415 |
| TSPA | common edges | to the best ILS solution | -0.580 |
| TSPA | common nodes | average to all other local optima | -0.438 |
| TSPA | common nodes | to the best of 1000 local optima | -0.470 |
| TSPA | common nodes | to the best ILS solution | -0.659 |
| TSPB | common edges | average to all other local optima | -0.653 |
| TSPB | common edges | to the best of 1000 local optima | -0.489 |
| TSPB | common edges | to the best ILS solution | -0.589 |
| TSPB | common nodes | average to all other local optima | -0.473 |
| TSPB | common nodes | to the best of 1000 local optima | -0.590 |
| TSPB | common nodes | to the best ILS solution | -0.642 |

### Charts

### TSPA

![](TSPA_similarity.png)

### TSPB

![](TSPB_similarity.png)


## Checker

Yes, all 1000 local optima of each instance were checked with the solution checker (in C++ from the
coordinates), values are the same.

## Code

optima.cpp (C++, standard library only), report.py (Python). Link:
https://github.com/tomasz-pres/evolutionary-computing.git

## Conclusions

- all 12 correlations are negative (-0.42 to -0.66): better local optima (smaller f) are more similar to
  each other and to the very good solutions, so the problem is globally convex for both measures
- the local optima share many nodes (on average ~86 of 100 on TSPA, ~82 on TSPB) but much fewer edges
  (~43 on TSPA, ~41 on TSPB): it is easier to find which nodes to select than in which order to visit them
- the correlation with the best ILS solution is stronger than with the best of 1000 local optima
  (TSPA edges -0.58 vs -0.42, nodes -0.66 vs -0.47), the best of 1000 is only a local optimum itself,
  so it is a worse "center" of the good solutions
- average similarity with common edges gives the strongest correlation of the edge versions (-0.65 on
  both instances)
- this explains why ILS and LNS work: a good solution is close to other good solutions, so searching
  near the current good solution (small perturbation, partial destroy) is better than starting from
  random solutions (MSLS)
