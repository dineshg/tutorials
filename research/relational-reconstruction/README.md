# When binary experiments require complex amplitudes

Revision 2, Dinesh Gamage. The PDF and editable LaTeX are accompanied by two standard-library Python programs and a synthetic count table. No trial data were collected. The proofs in the paper establish the general statements. The checks exercise finite instances.

## Changes since the nine-page version

- Pages 2–6 replace two objective-specific constructions with a criterion for every vector of allowed row errors. The original upper bounds are unchanged. One split of the trine protocol achieves both the uniform mean and worst-input minima simultaneously. The proof now works for a fixed discrete source of shared randomness, including the case where no event has the desired critical probability. Three unequal contrasts are also treated for worst-case error.
- Pages 7–10 bound the minimum contrast gain, characterise equality in the fixed-device setting, estimate the stability of each Gram matrix and give a test and sample-size guarantee. Batle and Bednorz's determinant bound and the earlier exclusion results are identified explicitly.
- Pages 11–17 require finite single-channel response dimension instead of postulating a finite binary space. A lemma gives the implication, and the polynomial example shows how an infinite model avoids it. The strict dimension threshold is 7/9. The quaternion example attains that ratio without asserting a quaternionic independent product.
- Pages 18–21 treat geometry separately. The rank-15 reconstruction now includes an invertibility check, an explicit local torsion obstruction and a global period test. The curvature examples distinguish conditional uniqueness from global underdetermination.
- Page 22 links the references and discloses the use of AI assistance.

## Build and reproduce

Use Python 3.9 or later and a recent TeX Live distribution with latexmk, TikZ, newtx and the other packages listed at the top of manuscript.tex. Run the commands separately in the extracted directory.

```sh
latexmk -pdf -halt-on-error manuscript.tex
python3 -B verify.py
python3 -B contrast.py example.csv --mass 0.8 --alpha 0.05 --design-gain 1/3 --beta 0.1
python3 -B contrast.py example.csv --mass 0.7
```

The test accepts a square headerless CSV with one row of nonnegative integer counts per input and the same positive total in each row. The assumed lower bound on the probability of the largest flag value is supplied by --mass. It is external to the table. The optional --design-gain is a pre-specified alternative for sample planning. A value estimated after seeing the data does not establish prospective power.

For the illustration, the gain is 3/10, the margin is about 0.037533 and the upper confidence bound on the mass under the singular model is about 0.737533. At level 0.05 the null is rejected at 0.8 and retained at 0.7. The first planning example gives 805 trials per input for an ideal exclusion alternative. The program uses fractions for the inverse and gain, with ordinary floating point for logarithms, square roots and decisions.

The verification run checks 580 split-trine cases and 816 simulations across three contrast strengths and eight flag laws. It also checks the stated dimensions, symmetric table identities, sampling examples and the curvature matrix rank and kernel. The curvature check starts with the six sectional coefficients. It verifies the operator algebra and does not differentiate the metric. The SIC checks use the resulting table formulas and do not construct a SIC in arbitrary dimension.

## Questions for independent mathematical review

1. Can the finiteness lemma be deduced from known results about algebras with involution, or sharpened? The proof uses the radical only for a quotient of inner product spaces. It is important that arbitrary multipliers need not act on that quotient.
2. Has the exact tolerance region for a fixed coordination law, or the equality characterisation for minimum gain, appeared under a different name? The literature search was targeted and does not establish priority. The 1/12 special case and the determinant inequality already have prior sources.
3. Which operational procedures justify the complete analyser family and the independent-product assumption? A table by itself does not establish either.
4. The geometric appendix assumes a smooth Lorentz connection and the vacuum equation. It does not supply their microscopic origin. The rank calculation alone never implies existence.

The earlier PDF was preserved separately. This package contains the revised draft only.
