# Sensitivity to reference units

Replace only the three rows in `relative.tsv` together in a temporary lookup. In the original graph the kilogram enters the mass comparison and the joule and pascal enter the numerical reporting of energy and pressure. Removing all three reporting choices separates the physics from the choice of standard. All named unit entries retain their original meanings.

These formulas return ratios for any admissible pair of comparators. A reference is an argument to each comparison, with its reading normalized to one. No particular reference object, numerical calibration or public scale is fixed. Algebra on the resulting quantities must retain the common scale. For example, an acceleration comparison fixes the whole family of masses up to a common positive multiplier. This multiplier cancels from the energy and pressure ratios when used consistently. Choosing different physical comparators generally changes individual readings, while paired values retain their ratio.

## Worked checks

- In an isolated pair with acceleration magnitudes 2 for the specimen and 6 for the reference, the specimen has relative mass 3. A second specimen with relative mass 6 is twice as massive. Choosing a reference twice as massive gives readings 1.5 and 3. Nonzero opposing accelerations and classical momentum balance are required.
- Let two equally likely microstates have kinetic plus potential totals of 4 and 10 in any consistent scale. With baseline total 1 and reference kinetic energy 3, the reading is (7 − 1)/3 = 2. Multiplying all four quantities by 5 gives (35 − 5)/15 = 2. Adding a constant to all potentials also cancels against the baseline. The reference kinetic energy is unaffected by that potential shift.
- A normal inward load of 12 over area 3 gives twice the pressure of a normal load of 4 over area 2. Rescaling all forces or all areas by a common positive factor leaves this comparison unchanged. A purely tangential test load gives zero pressure.

A dependency traversal through the overlaid local graph finds no SI package in any of the three closures. The gravity and dynamics assumptions still enter through mass, and energy additionally uses a statistical description. No conclusion about a universal unit system follows from these three comparisons.

## Technical references

- [NIST SP 330, section 2](https://www.nist.gov/pml/special-publication-330/sp-330-section-2) covers quantity values relative to standards and ratios of like quantities.
- [Western University mechanics notes, chapter 1, page 4](https://physics.uwo.ca/~mhoude2/courses/PDF%20files/physics1501/Ch1-Newton_Mechanics.pdf#page=4) treat relative inertial masses from two-body accelerations.
- [Stanford statistical mechanics, section 2.9](https://web.stanford.edu/~peastman/statmech/statisticaldescription.html) gives probability-weighted ensemble averages.
- [OpenStax University Physics I](https://openstax.org/books/university-physics-volume-1/pages/preface) covers conservative mechanical energies and pressure.
