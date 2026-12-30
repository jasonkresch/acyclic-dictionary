# Molecular structures and ideal compositions

This standalone Python 3 module annotates selected noun senses in the supplied inventory. Run it from the parent directory with the inventory alongside the molecules folder.

```
python3 molecules/build.py all.jsonl molecules.jsonl
python3 molecules/test_build.py all.jsonl
```

The build needs only the standard library. It joins on reviewed concept IDs, keeps the original label of every matched sense, checks for duplicates and sorts by label. The output adds proposals to accompany the original English text. It includes no replacement glosses.

## Reading an entry

The **particle** assumption associates an atom with its nuclear proton count, its atomic number. The **matter** assumption supplies a chosen molecular species, sample constituent or ideal formula unit and, when present, a chemical bonding model. Mathematics supplies counting, equality, increasing order, finite lists and relations. A number alone does not identify a physical substance independently of these assumptions.

The sequence **Z** lists the distinct atomic numbers in increasing order. The paired sequence **n** gives the count at each corresponding position. A parenthesized single entry denotes a one-term sequence. The JSON object **counts** encodes the same map with decimal strings as keys. Absent elements have count zero in this represented entity. Composition for a material component refers only to the chosen component. For an extended solid, the numbers specify a stoichiometric unit and do not imply the existence of a discrete molecule.

The symbol ∧ requires each stated condition. For a molecular graph, **q** is the net charge in units of positive elementary charge and **G** is the labeled bond graph. The sign ≅ means that a vertex renumbering preserves atomic numbers, formal charges and bond orders in the indicated representation. The graph object uses one-based atom IDs. Its Z array repeats an atomic number once per atom in graph order, including hydrogens. Its q array holds signed formal charges per atom. Each bonds entry is an undirected triple [first atom ID, second atom ID, integer bond order]. The array order is a serialization choice. Equal molecules need not have identical vertex numbers.

A single, double or triple bond is written – or = or ≡ respectively. Subscripts count attached hydrogen atoms in the condensed drawing. A group like CH₃ uses carbon as its linking atom, and HO or OH links through oxygen. A parenthesized branch returns to its starting atom. Paired superscript digits ¹, ² and ³ close single bonds between the two marked group centers. They are ring identifiers. Bracketed superscript signs such as [O⁻] indicate atomic formal charge. A square-bracketed formula on a row without a graph simply restates the stoichiometry in chemical symbols.

## Scope and counterexamples

A **model** entry targets molecular identity under ordinary ground-state molecular conventions with a neutral net charge. It identifies the specified species up to atom relabeling, ignoring isotope masses and ordinary conformational changes. Conventional Lewis drawings select one representative for comparison. Normalize equivalent resonance and aromatic drawings to the same representative before testing isomorphism. The module does not implement resonance normalization or infer electronic states. A double bond in a drawing need not imply localized electron density. No model row asserts an entire descriptive gloss, bulk phase, purity, use, abundance or history.

A **partial** entry may encode one possible molecular form, a single constituent, or a formula with no bond graph. These rows flag what the formula leaves open. A graph lacking stereochemical labels is insufficient where those labels determine the sense. An example of an open-chain sugar is a representative of one form. Its specific structure is not required of every molecule in a mixture of forms.

| Sense | Counts by atomic number | Condensed graph | Distinguishing test |
|---|---|---|---|
| water_s1 | 1 ↦ 2, 8 ↦ 1 | H–O–H | Both hydrogens meet the same oxygen. Heavy water still fits because neutron counts are absent. |
| propanal_s1 | 1 ↦ 6, 6 ↦ 3, 8 ↦ 1 | CH₃–CH₂–CH=O | The carbonyl carbon touches one hydrogen and one carbon. |
| propanone_s1 | 1 ↦ 6, 6 ↦ 3, 8 ↦ 1 | CH₃–C(=O)–CH₃ | The carbonyl carbon touches two carbons. |

The last two rows are constitutional isomers. The neighbor test is invariant under graph relabeling. The stored lactose and maltose examples share even their graphs because the representations omit stereochemistry. Calcite and aragonite share formula counts and require crystal information. Ozone represents an elemental molecule. Separate element senses remain outside this module.

## Files and verification

The catalog.tsv file records each concept, target kind, reference name, composition, structural shorthand, note and public source URL. Source links support the selected compound or component. They do not validate every source alias or historical claim. The symbols.tsv file is the required subset of the [IUPAC CIAAW element table](https://ciaaw.org/atomic-weights.htm). Its keys match the separate full element table. The [IUPAC definition of atomic number](https://goldbook.iupac.org/terms/view/A00499) supplies the proton-count interpretation.

* [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/) provides formulas and structure records, including [water](https://webbook.nist.gov/cgi/inchi?ID=C7732185), [propanal](https://webbook.nist.gov/cgi/cbook.cgi?ID=123-38-6) and [acetone](https://webbook.nist.gov/cgi/cbook.cgi?ID=67-64-1). Additional compound records come from PubChem and EMBL-EBI ChEBI and PDBe. Mineral records come from the Handbook of Mineralogy. Exact entry URLs are in the catalog.
* Representative valence drawings follow the conventions illustrated for [ozone](https://www.bu.edu/quantum/courses/ch102-summer-2010/text/answers/Chapter06.pdf#page=27), [carbon monoxide](https://chem.libretexts.org/Courses/Brevard_College/CHE_310%3A_Inorganic_Chemistry/04%3A_Chemical_Bonding_and_Molecular_Geometry/4.05%3A_Formal_Charges_and_Resonance) and [sulfur dioxide](https://chemapps.colostate.edu/SustainabilityProfiles/Sustainability-Simple-Substances.pdf#page=3).

The catalog uses a small internal graph notation. Bare H, C, N, O and S denote atoms. Adjacent atoms are singly bonded unless marked with = or # for a double or triple bond. A hyphen explicitly marks a single bond. Parentheses branch and paired digits close a ring by a single bond. A dot alone means no structure is supplied. The builder expands implicit hydrogens using bond-order totals 4 for C, 3 for N and 2 for O. Sulfur has total 4 solely in the selected sulfur dioxide representation. Explicit H has total 1. Charged [C-], [O+] and [O-] have totals 3, 3 and 1. This restricted notation is only intended for the curated entries.

The tests verify the inventory join, positive integral counts, numeric key order, charge balance, undirected edge uniqueness, bond orders, atom valences, connectedness and equality of graph counts with the separately entered compositions. They also check the constitutional-isomer witness, stereochemical and mineral collisions, water and selected malformed graphs. These checks verify internal consistency and selected semantic consequences. A matching formula and plausible valences alone cannot certify the correct isomer.
