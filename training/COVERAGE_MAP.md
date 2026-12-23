# Coverage map: data route for every name

Names in the file: 1004 (the issues say 1,005; the file has 1004).
First pass by rules, read section by section. Not checked name by name.

## Main route (first route listed for each name)

| Main route | Names |
|---|---|
| GENERATE | 443 |
| PUBLIC | 268 |
| HAND | 132 |
| SCRIPT | 83 |
| PARKED | 57 |
| EDIT_OP | 14 |
| INFER | 7 |

Names that use a route at all (a name can use several):

- a public dataset helps: 430
- we generate known-answer clips: 554
- a script measures it: 246
- names that fell to a section default, not a listed rule: 4

## By section (main route)

| Section | PUBLIC | GENERATE | SCRIPT | HAND | PARKED | INFER | EDIT_OP |
|---|---|---|---|---|---|---|---|
| A | 35 | 9 | 0 | 9 | 0 | 0 | 0 |
| B | 25 | 17 | 0 | 20 | 0 | 0 | 0 |
| C | 0 | 91 | 0 | 0 | 0 | 0 | 0 |
| D | 0 | 14 | 0 | 24 | 0 | 0 | 0 |
| E | 41 | 25 | 28 | 18 | 0 | 0 | 0 |
| F | 0 | 0 | 0 | 0 | 34 | 0 | 0 |
| G | 57 | 45 | 12 | 1 | 0 | 7 | 0 |
| H | 48 | 26 | 0 | 32 | 0 | 0 | 14 |
| I | 0 | 144 | 0 | 0 | 0 | 0 | 0 |
| J | 0 | 39 | 8 | 0 | 0 | 0 | 0 |
| K | 62 | 33 | 35 | 10 | 0 | 0 | 0 |
| L | 0 | 0 | 0 | 18 | 23 | 0 | 0 |

## What the routes mean

- PUBLIC    a public dataset covers the family; exact label match still to confirm
- GENERATE  we render clips where the answer is known by construction
- SCRIPT    measured by a signal tool, not learned (levels, sizes, tempo, offsets)
- HAND      needs real footage labelled by AI and checked by us
- PARKED    story roles (item 3), on hold by the owner
- INFER     not directly visible or audible in a finished video; low-confidence at best
- EDIT_OP   an editing operation that leaves no trace in the finished video
- Several routes can be joined with "+". The first one is the main route.
