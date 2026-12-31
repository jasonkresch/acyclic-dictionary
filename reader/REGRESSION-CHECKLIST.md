# Acyclic Dictionary release checklist

Use the HTML intended for publication. Check the release at desktop width and phone width in a clean browser session. If a check fails, record the sense, width and steps, fix the underlying issue, and repeat the checks.

## Run the tests

1. Run `sh reader/category/build.sh` from the repository root using the [reproduction instructions](category/). This verifies the packaged graph and runs the DOM tests.
2. With Playwright and Chromium available, run `node reader/browser.cjs dictionary/Acyclic-Dictionary-Shared.html`. Set `CHROME_BIN` for a system Chromium if needed. This uses mouse and simulated touch input with the network disabled.
3. Open [Reader checks](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Reader-Checks.html) and select **Run checks**. Expect every row to pass at 1440 and 390 pixels. These tests run inside browser frames. For a local run, serve the repository over HTTP and open `dictionary/Reader-Checks.html`.
4. Verify the public reader after deployment and the downloaded file offline. Confirm the displayed counts and exported rows match [release data](../results/category/summary.json). Repeat manual touch checks on a phone when available.

## Navigation and layout

- [ ] The reader loads without errors. The definition contains working links, the sense dropdown is visible and the tree is present. Changing modes and returning to Plain restores all three.
- [ ] Search for `bank_s1`, switch to `bank_s2`, and verify the definition, tree and URL change together. Test back, forward, refresh and a direct sense link.
- [ ] In `organism_s1`, follow **living** to `alive_s1` and **having** to `have_s2`. In `manner_s1`, **performed** opens `perform_s1`. The sentence reads normally.
- [ ] Click and tap **to** in `act_s2`, **of** in `group_s1`, and both in `addition_s2`. Each opens the correct grammar form, including in desktop view.
- [ ] In `have_s2`, **sense** opens `sense_s2`. In `concrete_s4`, **senses** opens `sense_s3`. Inspect sense links distinguishes lookups and prerequisites.
- [ ] Prerequisites appear left and dependents right. Expand, collapse, change levels, zoom, fit and navigate nodes. Check start, grammar and kernel indicators. The page does not overflow on a phone.
- [ ] Start a fresh session. Check **Widest reach** in both the tree and full list. Try all five dependent orderings. The samples use real direct dependents, avoid repeated aliases, and change with the ordering. Check the searchable full list.

## Meanings, examples and notation

- [ ] In `beer_s1`, **hops** opens `hops_s1`. Beer is an optional example there, absent from the prerequisite tree. Check the analogous links from `sage_s3` to *Salvia* and from `aquatic_mammal_s1` to the whale example.
- [ ] In `whole_s2`, **one** is clickable and goes to `one_s8`. The number sense `one_s1` shows successor notation. `not_s1` shows negation and NAND. `unpaired_s1` uses pair notation without a sock prerequisite.
- [ ] The water entry links to hydrogen and the mathematical kernel. The kernel opens as a selectable node with notation and dependents. Check the electron equations, particle tab, grammar guide and notation filters.
- [ ] The countries index shows 195 countries and seven continents. France as a state links to country and Europe. Europe links to continent. The author sense stays separate.
- [ ] Cognac and Armagnac lead to brandy. Chianti leads directly to wine and Tuscany. Each geographical link opens the place sense. The broad categories include the drinks in their list of dependents.
- [ ] Gregorian calendar links to a general date and to solar calendar, which links to calendar. Confirm the rule gives a leap day in 2000 but not in 1900 or 2100. Check the two other leap-year labels too.
- [ ] The two meanings of residence link to living somewhere. A prism disperses light by wavelength. Spatial scattering has no direct input from the emotional meaning of *loosely*.
- [ ] Follow **put** and **print** in `print_s8`. Both are prerequisites. Follow **written** and **symbol** in `written_symbol_s1`. Neither needs a printing process or a publication. **Prints** in the computer printer entry opens the physical process sense.
- [ ] Fleeing and fighting appear as optional context for `fear_s1`. Clicking **fight** there opens the ordinary verb. No path from the core definition reaches a battle or military service. In `catch_s14`, **so** opens its grammar guide.
- [ ] Search for **attack**, **fight**, **anxiety** and **orderly** by spelling. The general senses come first. Explicit IDs and the numbered dropdown still reach the military and clinical senses. In `attack_s1`, **attack** opens the general act and **military force** opens the unit.
- [ ] A branch of the armed forces, feudal tenure and duty in the armed forces are three separate meanings of *military service*. Check the link from *conscription*. Verify **position** in *orient* opens a location.
- [ ] Search **person** and check all four senses. The everyday reading links to **human being**. Follow its **person** link to the philosophical sense with **entity**, **has** and **mind** as inputs. Read the first-person explanation. Confirm **human being** is visible among the biological noun’s dependents.
- [ ] The noun **human** is an input with a clickable lookup for **genus Homo**. The adjective in `human_s4` leads to **human being**. Verify **part** in `piece_s1` opens the general part and **judgment** in `deem_s1` opens the opinion sense.

- [ ] Follow both autonomic branches to **autonomic nervous system**, then **nervous system** and **gland** to **organ**. Neither branch requires the other. Check **accord** does not depend on anatomy.
- [ ] Follow the family sense of **relationship** to **adoption** to **parent**. Verify **taxonomy**, **generation**, **DNA** and **loved one** do not require legal adoption.
- [ ] Follow figurative **thrust** to **force**. Confirm **prominent**, **salient**, **striking**, **outstanding** and **spectacular** use the attention sense of **focus** and have no path to figurative **thrust**.
- [ ] Follow **face** to **head** to the whole **body**. Follow the torso reading to both the whole body and head. Open the optional **forehead** link in *face* and **face** in *head*. Verify the reverse dependencies are absent.
- [ ] Follow **hire** to **work** and **pay**. Follow the optional **job** link to the task sense. Check **chartered** opens the rental reading and **employee** opens the employment reading. Verify **use** has no residual dependency on the phrase *put to work*.
- [ ] Confirm **union** in *bound* opens the state of connection, **chemical compound** opens **chemical bonds**, and the labor sense of **union** still links to **employees**.

- [ ] Select **lisp** and follow **s**, **z** and **th** to the two letters and a digraph. Check the programming language separately. Follow **S** in **pothook**.
- [ ] Confirm physical **object** uses **entity**. Only the grammatical reading should lead directly to **grammar**. Follow **grammar** to **language** and **word**, then **word** to **language**.
- [ ] Search for **find**. Compare detection, finding by chance, and finding after a search. Follow **come upon** to detection and **convict** to the decision sense.
- [ ] Follow **work of art** to art as a collection and then to artistic creation. Painting and sculpture belong in optional context.

## Coverage and publication

- [ ] Follow the grammar directory link in both coverage headers. Match both counts to the directory, switch the word form and grammatical role filters separately and together, then search for **the** and open its guide. Verify that the filters do not change coverage.

- [ ] Both tables and the selected definition show ordinary spellings, including spaces and capitalization. Check **have in mind**, both **principle** links and **have**. Check the capitalization of **Chianti** and **Tuscany** in the reader. Hover for meanings. Search by spelling and by ID. Open the right sense from both tables and confirm exported IDs remain exact.
- [ ] Entries, grammar forms, the symbols index and its filters use reader-facing descriptions. No internal audit labels or reviewer instructions appear. Check that formulas, limits and examples remain available. Old notation bookmarks must still resolve.
- [ ] In each table at both widths, expand rank zero by click and keyboard. Verify 32 mathematical, 20 contextual and 31 grammar-only links. Compare all 83 IDs and counts with inputs.tsv. Search for **electron** and open the exact sense. The total is 83 supplied plus 1,358 derived. Collapse the row. **Rank all terminals** must start at zero with no duplicate input list.
- [ ] Check thresholds, slider, rank box, search, all-terminals toggle, the three percentage measures, exported table and final 100% row. The standalone coverage page agrees.
- [ ] Check every dependency points to a lower depth, all 38 grammar scenarios agree with independent recomputation, and all start counts match the current graph.
- [ ] Confirm the reader, index, navigation and landing page contain only the current edition. There are no superseded rankings or former-start badges.
- [ ] Verify credits, notices, offline startup, shareable deep links and the release digest. On GitHub Pages check the deployed revision and use a fresh load to rule out stale cached content.
