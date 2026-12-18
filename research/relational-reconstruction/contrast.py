"""Minimum contrast gain and one-sided rank test for square count tables.

Usage: python3 contrast.py example.csv --mass 0.8 --alpha 0.05
Only standard-library Python is required. The sampling design and flag
assumptions are described in Theorem 5 of the manuscript.
"""
import argparse
import csv
from fractions import Fraction as F
from itertools import combinations
from math import floor, log, sqrt


def eliminate(rows, inverse=False):
    """Exact reduced row echelon form. Optionally augment by an identity."""
    n, m = len(rows), len(rows[0])
    if any(len(row) != m for row in rows) or (inverse and n != m):
        raise ValueError("Inconsistent matrix dimensions")
    a = [list(map(F, row)) for row in rows]
    if inverse:
        for i, row in enumerate(a):
            row.extend(F(i == j) for j in range(n))
    pivots = []
    for j in range(m):
        r = len(pivots)
        k = next((i for i in range(r, n) if a[i][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        denom = a[r][j]
        a[r] = [x/denom for x in a[r]]
        for i in range(n):
            if i != r and a[i][j]:
                mult = a[i][j]
                a[i] = [x-mult*y for x,y in zip(a[i], a[r])]
        pivots.append(j)
    return pivots, a


def rank(rows):
    return len(eliminate(rows)[0])


def gain(table):
    """Use the inverse on the zero-sum subspace. Entries must be exact."""
    n = len(table)
    if n < 2 or any(len(row) != n or min(row) < 0 or sum(row) != 1 for row in table):
        raise ValueError("Expected a square stochastic matrix with at least two rows")
    pivots, reduced = eliminate(table, inverse=True)
    if len(pivots) != n:
        return F(0)
    inv = [row[n:] for row in reduced]
    diameter = max(sum(abs(x-y) for x,y in zip(a,b)) for a,b in combinations(inv,2))
    return F(2)/diameter


def assess(counts, mass, alpha):
    n = len(counts)
    if not 0 <= mass <= 1 or not 0 < alpha < 1:
        raise ValueError("Mass must be in [0,1] and alpha in (0,1)")
    if n < 2 or any(len(row) != n or min(row) < 0 or
                    any(type(x) is not int for x in row) for row in counts):
        raise ValueError("Use a square table of nonnegative integer counts, size at least two")
    trials = sum(counts[0])
    if not trials or any(sum(row) != trials for row in counts):
        raise ValueError("All rows must have the same positive number of trials")
    eta = gain([[F(x,trials) for x in row] for row in counts])
    margin = sqrt((log(2**n-2)-log(alpha))/(4*trials))
    return eta, margin, min(1.0, 1-float(eta)+margin), float(eta) > 1-mass+margin


def sufficient_count(n, true_gain, mass, alpha=0.05, beta=0.1):
    """Sufficient number of trials per input under the design of Section 08B."""
    if n < 2 or not (0 < alpha < 1 and 0 < beta < 1):
        raise ValueError("Require n >= 2 and alpha and beta in (0,1)")
    if not (0 <= true_gain <= 1 and 0 <= mass <= 1):
        raise ValueError("Gain and mass must lie between zero and one")
    gap = true_gain - (1-mass)
    if gap <= 0:
        return None
    subsets = 2**n-2
    k = sqrt(log(subsets)-log(alpha))/2 + sqrt(log(n*(n-1)//2*subsets)-log(beta))
    return floor((k/gap)**2)+1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("counts", help="headerless CSV, one input per row")
    parser.add_argument("--mass", required=True, type=float, help="assumed lower bound p on largest flag mass")
    parser.add_argument("--alpha", default=0.05, type=float)
    parser.add_argument("--design-gain", type=F, help="optional pre-specified alternative gain, e.g. 1/3")
    parser.add_argument("--beta", type=float, default=0.1, help="target miss probability for planning")
    args = parser.parse_args()
    try:
        with open(args.counts, newline="", encoding="utf-8-sig") as src:
            counts = [[int(x) for x in row] for row in csv.reader(src) if row]
        eta, margin, upper, reject = assess(counts, args.mass, args.alpha)
        if args.design_gain is not None:
            planned = sufficient_count(len(counts), args.design_gain, F(str(args.mass)), args.alpha, args.beta)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Minimum gain = {eta} ({float(eta):.6f})")
    print(f"One-sided margin = {margin:.6f}")
    print(f"Upper confidence bound on largest mass under singular branches = {upper:.6f}")
    print(("Reject" if reject else "Do not reject") +
          f" the singular-branch null at p = {args.mass:g}, alpha = {args.alpha:g}.")
    if args.design_gain is not None:
        print("Design trials per input:", planned if planned else "no separation by this bound")
    print("Requires fixed independent trials and the assumptions of Theorem 5.")


if __name__ == "__main__":
    main()

