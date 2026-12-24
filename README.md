# Railway design entry — tuned slime mould

entry.py designs a rail network from population data (people cells + peaks) using a
tuned Physarum tube-flow model (Tero et al. 2010). One recipe for every city; no
stored networks, no place names, no internet; deterministic (fixed seed, step-counted).

Practice score on the kit's 5 cities: **111.7** (the reference slime mould scores 129.5),
beating the real railway in 4 of 5 (Berlin 59.7, Madrid 89.9, Vienna 108.9, Warsaw 150*,
Seoul 150*). Deps: numpy + scipy only.

Run: python entry.py city.json network.json

## Submission text (1 per line, per the brief)

1. Practice score: 111.7 (reference slime mould = 129.5; real railway beaten in 4 of 5 practice cities).

2. How the recipe works: A tuned Physarum tube-flow network — the food sources are the 50 population peaks plus the ~150 densest remaining cells held at least 1.4 km apart, and a conductance field diffused between them over 240 fixed steps thickens heavily-flowed tubes and prunes quiet ones, leaving a loop-rich, direct, population-threading rail. It is deterministic (fixed seed, step-counted not timed), one uniform recipe for every city, no stored networks or place names, numpy+scipy only.

3. The change that saved the most track: none of my changes cut track length — the score is gated by winning the three tests, and my one big lever (raising FOOD from the mould's 110 to 200) ADDED track but won the people-near test in Berlin/Madrid/Vienna, cutting the score 129.5 to 111.7. The only track-saving change I tested (clustering the food sources, spacing 1.4 to 0.7 km) did shorten the network but dropped people-near coverage and scored worse (134.9), so I kept the mould's 1.4 km spread.

4. Where I think it will fail: dense megacities like Seoul, where the real railway covers ~72.5% of the population and a uniform-density mould network reaches only ~67% (loses people-near, scores 150); and sprawling smaller cities whose real railway is much shorter than the mould's spread-out network — Warsaw over-tracks at 650 km vs the real 421 km and hits the 150 cap despite winning all three tests. One uniform recipe cannot give dense megacities more coverage while keeping the track short in sprawling cities, so I expect hidden cities of either shape to score 150.
