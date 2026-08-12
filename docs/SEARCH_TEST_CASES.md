# Search test cases

Run against `GET /search?q=...` after the stack is up. Suggestions should appear within about one second after the 300 ms debounce.

## Exact searches

| # | Query | Expected |
| --- | --- | --- |
| 1 | `Nike` | Nike products ranked first |
| 2 | `Samsung` | Samsung phones / earbuds |
| 3 | `Yoga Mat` | Yoga mats |

## Partial searches

| # | Query | Expected |
| --- | --- | --- |
| 4 | `wireles` | Wireless headphones / earbuds |
| 5 | `laptop bag` | Laptop bags / backpacks |
| 6 | `run` | Running shoes |

## Spelling mistakes

| # | Query | Expected |
| --- | --- | --- |
| 7 | `nik shose` | Nike shoes |
| 8 | `samsng phone` | Samsung phones |
| 9 | `wireles hedphone` | Wireless headphones |

## Brand and category

| # | Query | Expected |
| --- | --- | --- |
| 10 | `Sony` | Sony audio products |
| 11 | `Smartphones` | Phone category |
| 12 | `JBL speaker` | JBL Bluetooth speakers |

## Semantic searches

| # | Query | Expected |
| --- | --- | --- |
| 13 | `something to carry my laptop` | Laptop bags / backpacks |
| 14 | `device for listening to music` | Headphones, earbuds, or speakers |
| 15 | `shoes for morning running` | Running shoes |

## No suitable results

| # | Query | Expected |
| --- | --- | --- |
| 16 | `quantum spaceship hull plating` | Empty or very low-scoring unrelated leftovers |
| 17 | `zzzzqwerty` | Empty list |

## How to measure latency

```bash
python backend/scripts/run_search_tests.py
```

Record average `took_ms` from the JSON responses into the README performance table.
