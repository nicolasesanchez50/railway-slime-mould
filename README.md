# Railway design entry — tuned slime mould

entry.py designs a rail network from population data (people cells + peaks) using a
tuned Physarum tube-flow model (Tero et al. 2010). One recipe for every city; no
stored networks, no place names, no internet; deterministic (fixed seed, step-counted).

Practice score on the kit's 5 cities: **111.7** (the reference slime mould scores 129.5),
beating the real railway in 4 of 5 (Berlin 59.7, Madrid 89.9, Vienna 108.9, Warsaw 150*,
Seoul 150*). Deps: numpy + scipy only.

Run: python entry.py city.json network.json
