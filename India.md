# Keep three artists on one page

**Zeel Patel · Proposed FOSS United project grant · ₹3,60,000 over 12 months**  
Project plan · 21 December 2026 · Funding requested

### The case

A [Mughal manuscript page](https://www.metmuseum.org/art/collection/search/447051) at The Met is attributed to Shravana, Dasavanta and Tara. In the [14 December export](https://github.com/metmuseum/openaccess/commit/db75f3399deff7274a286bee74f7eb966af0411a), their identifiers appear as one value, `16485713479816552`. The [museum API](https://collectionapi.metmuseum.org/public/collection/v1/objects/447051) gives three IDs, `164857`, `134798` and `165522`. Even the final digit is missing from the export.

I built a [Python tool](keys/recover.py) to recover candidate links and [a separate check](keys/validate.py) to compare them with museum records. On a fresh draw of 100 India-tagged objects I recorded the predictions before looking up the answers. I could propose IDs for 64. All 64 agreed with the API, counting repeated IDs and ignoring order. A later historical comparison raised that to 92. The other eight remain blank. [Inspect the results](keys/scores.json).

I’m seeking support to make that check reusable by Indian researchers who work from downloaded catalogues. Each link should carry its evidence, retain qualifiers such as “attributed to” and be easy to reject. The museum’s records stay untouched.

### Proposed milestones

| Timing | Public deliverable | Maintainer budget |
|---|---|---:|
| Months 1–3 | Package the working [release check](keys/guard.py) as a command-line audit with tests for fused IDs, missing digits, reordered credits and ambiguous names. Publish the manuscript example and [this Ahmedabad drawing](https://www.metmuseum.org/art/collection/search/76035) as regression tests. | ₹90,000 |
| Months 4–6 | Select a second sample of 100 credited objects tagged `Country = India`, excluding every API record already seen. Freeze predictions before lookup. Publish the sampling rule, guesses, abstentions and every disagreement. Target at least 60 proposals with zero wrong links. | ₹1,20,000 |
| Months 7–12 | Test three subsequent exports, document any upstream fix and recruit two independent users in India to reproduce the audit. Publish a teaching notebook and the results of each attempt. | ₹1,50,000 |

The budget covers 240 maintainer hours at ₹1,500 per hour. I’d publish quarterly progress reports and keep unresolved credits out of the verified dataset. Even if the export is fixed, researchers can check older downloads offline.

### Working in public

I will hold at least one open clinic or walkthrough every quarter, publish quarterly notes on failures and progress, and be available for periodic sponsor check-ins. I plan to run the project from India. I have no institutional partnership or confirmed outside users to report. Anyone can try the [command-line check](CLI.md) on a downloaded file and report a disagreement. The identifiers are proposals, and a successful join does not establish authorship.
