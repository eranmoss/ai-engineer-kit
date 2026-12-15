<!-- cookbook §9.6 (golden rulings) · status: Adopting · purpose: Real output — a validator reporting OK over a registry full of known-wrong facts -->

# Example — the validator said OK; the registry was wrong

Real output from the POI registry, 15 August 2026. Both tools ran against the same
database, minutes apart.

## What the aggregate validator said

```
{"event":"city","city":"orlando_area_florida_fl","live":272,"districts":42,"day_trips":18}
{"event":"WARN","check":"containment-distance","city":"orlando_area_florida_fl",
 "child":"Magic Kingdom® Park","parent":"Walt Disney World® Resort","km":4.6,
 "city_median_km":0.2,"why":"LLM containment claim geometrically suspect — review"}
{"event":"HIERARCHY_OK","cities":14,"fails":0,"warns":39}
```

**Zero failures.** Read that line and you would ship.

Worse, look at what it *chose* to warn about: Magic Kingdom nested inside Walt Disney
World — which is correct, and one of the anchor facts the whole tree was built to get
right. The heuristic flagged it because Orlando's median containment distance is 200 m and
a theme park is bigger than that. Thirty-nine warnings, mostly correct nestings.

## What the named-anchor checker said, same data

```
{"event":"FAIL","check":"GT-ORL-01","found":2,"names":["Epic Universe","Universal Epic Universe"],
 "why":"Epic Universe minted twice — products on the twin lose the Universal nesting"}
{"event":"FAIL","check":"G-TOWN-PARENT","city":"lisbon","parent":"Évora","children":15,
 "why":"a destination-tree CITY/TOWN must never be a venue parent"}
{"event":"FAIL","check":"GT-SEV-01","city":"seville","child":"Royal Chapel of Granada (Capilla Real)",
 "forbidden_parent":"Alhambra (Alhambra de Granada)"}
{"event":"FAIL","check":"GT-MAD-01","child":"Mirador De La Catedral","parent":"Segovia Cathedral",
 "km":68.9,"max_km":3}
{"event":"GOLDENS_FAIL","assertions":18,"venues":2548,"fails":22,"warns":13}
```

**Twenty-two failures**, including a duplicated flagship venue, thirteen forbidden
town-parents that a previous manual fix had silently resurrected, a chapel in Granada's
city centre parented inside the Alhambra, and a viewpoint pinned 68.9 km from the
cathedral it belongs to.

## The lesson

An aggregate validator measures the *shape* of the data: counts, medians, ratios. Shape
was fine. Every one of those twenty-two facts was individually false and none of them
changed the shape enough to notice.

Two consequences worth internalising:

**Statistics cannot catch a wrong fact, only an unusual one.** The forbidden parents were
perfectly ordinary-looking; the correct Disney nestings were the statistical outliers. The
heuristic inverted the truth.

**A warning list that is mostly false alarms is worse than no list.** Thirty-nine warnings
where the majority are correct nestings trains everyone to skim past the real ones — which
is exactly how thirteen resurrected town-parents survived several "verified" builds.

Named anchors are cheap. Eighteen assertions, harvested from decisions already made, found
what a full statistical suite missed entirely.
