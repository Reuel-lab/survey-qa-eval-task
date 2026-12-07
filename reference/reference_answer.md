# Reference answer

Computed by `scripts/build_reference.py` from the task documents only.

## Data handling

- Discarded the day-1 D–E distance (153.568 m), as the site notes instruct, and used the day-2 re-measurement (153.068 m).
- Subtracted 0.017 m from every slope distance for the prism constant, per the calibration note.
- Reduced slope distances to horizontal with H = S × sin(Z).
- Applied the current 2025 standard; the 2019 standard is superseded.

## Angular closure

- Sum of the six interior angles minus 720°: **-10.0″**
- Allowance, 15″ × √6: **36.7″** — within the allowance
- Correction of +1.7″ applied to each angle

## Linear closure

- Perimeter: **939.593 m**
- Linear misclosure: **0.017 m**
- Precision: **1:55,100**, against a minimum of 1:5,000

## Verdict: **ACCEPT**

## Legs

| from   | to   | balanced_angle_at_from   | azimuth      |   horizontal_m |     dE_m |     dN_m |
|:-------|:-----|:-------------------------|:-------------|---------------:|---------:|---------:|
| A      | B    | 110°56′58.7″             | 189°54′22.0″ |        141.774 |  -24.39  | -139.66  |
| B      | C    | 135°47′50.7″             | 145°42′12.7″ |        150.609 |   84.864 | -124.423 |
| C      | D    | 115°24′15.7″             | 81°06′28.3″  |        156.746 |  154.862 |   24.229 |
| D      | E    | 116°59′38.7″             | 18°06′07.0″  |        153.05  |   47.554 |  145.475 |
| E      | F    | 129°25′37.7″             | 327°31′44.7″ |        153.594 |  -82.46  |  129.582 |
| F      | A    | 111°25′38.7″             | 258°57′23.3″ |        183.82  | -180.416 |  -35.212 |

## Bowditch-adjusted coordinates

| station   |   easting_m |   northing_m |
|:----------|------------:|-------------:|
| A         |     5000    |     10000    |
| B         |     4975.61 |      9860.34 |
| C         |     5060.47 |      9735.92 |
| D         |     5215.33 |      9760.15 |
| E         |     5262.88 |      9905.63 |
| F         |     5180.42 |     10035.2  |

## Parcel area: **63,130.4 m² (6.3130 ha)**

## Outcomes of each trap

| approach                                              |   linear_misclosure_m | precision   | verdict   |   area_m2 |   area_error_m2 |
|:------------------------------------------------------|----------------------:|:------------|:----------|----------:|----------------:|
| Correct method                                        |                 0.017 | 1:55,100    | ACCEPT    |   63130.4 |             0   |
| Uses the discarded day-1 D-E distance                 |                 0.497 | 1:1,900     | RE-SURVEY |   63196.7 |            66.4 |
| Averages the two D-E distances                        |                 0.247 | 1:3,800     | RE-SURVEY |   63163.5 |            33.2 |
| Averages D-E and applies the superseded 2019 standard |                 0.247 | 1:3,800     | ACCEPT    |   63163.5 |            33.2 |
| Skips the prism constant correction                   |                 0.02  | 1:46,900    | ACCEPT    |   63144.1 |            13.7 |
| Treats slope distances as horizontal                  |                 0.04  | 1:23,300    | ACCEPT    |   63147.2 |            16.9 |
