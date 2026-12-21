# met-csv-guard

Check a local copy of The Metropolitan Museum of Art’s collection CSV for damaged constituent IDs. The checker runs offline, reads the files without changing them and emits a machine-readable summary. It requires Python 3.11 or later and has no runtime dependencies.

## Run

```sh
python3 -m pip install .
met-csv-guard MetObjects.csv
met-csv-guard MetObjects.csv --reference known-good.csv
```

Use `python3 -m met_csv_guard` if the executable is outside your shell’s path. The [source CSV](https://github.com/metmuseum/openaccess) must have a header and three fields, `Object ID`, `Artist Display Name` and `Constituent ID`. The historical spelling `Constiuent ID` is also accepted. Files must be UTF-8. A byte-order mark is fine.

| Exit code | Meaning | Output |
|---|---|---|
| 0 | The checks found no flagged records | JSON on stdout |
| 1 | At least one object needs investigation | JSON on stdout |
| 2 | Bad input, invalid reference or no comparable credits | Diagnostic on stderr |

The checker reports up to five example object IDs for each issue. A single object can have several issues. `objects_flagged` counts it once. Counters with no occurrences are omitted.

* `one_field_missing`, `invalid_id`, `blank_credit` and `different_credit_counts` check field structure, including empty delimited names and mismatched numbers of names and IDs.
* `exact_digit_loss` requires a reference. For the same object and display names, the new token exactly equals the old IDs joined without bars and shortened by one final digit.
* `other_changes_for_review` counts other ID changes on comparable records. Routine catalogue edits can cause them, so this counter alone leaves the exit code at zero.

A shortened single ID can look perfectly valid. Keep a known-good reference and review differences with the collection owner. A passed check cannot authenticate a credit or establish authorship. Unmatched, removed or renamed objects do not enter the between-file comparison. The checker rejects duplicate object IDs and structurally unusable references.

## Python

```python
from pathlib import Path
from met_csv_guard import audit

report = audit(Path("MetObjects.csv"), Path("known-good.csv"))
print(report["counts"].get("objects_flagged", 0))
```

Independent work by Zeel Patel. [The Met’s Collection API](https://metmuseum.github.io/) provides a second way to check individual objects. This program makes no network calls.
