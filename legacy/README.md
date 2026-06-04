# Legacy reference

These files are the **original** Class XII school project, kept here unchanged
so the historical behavior remains demonstrable. **Do not extend them.**

| File | Source |
| --- | --- |
| `original_main.py` | Reconstructed verbatim from the `.docx` report (the body of the `for i in a:` loop in choice 4 was cut off in the report and minimally restored). |
| `../tables/*.py` | The original ad-hoc table-creation scripts. |

The modernized, parameterized, validated, web-enabled rewrite lives under
[`../src/css_system/`](../src/css_system/).

## How the original behaves

- Connects to MySQL on `localhost` with `user=root, passwd=manager, database=test`.
- Prints a 5-option menu, reads **one** choice, executes it, and exits
  (there is no outer loop).
- Stores rows via raw, string-concatenated SQL (SQL-injection vulnerable).
- Treats phone numbers as `BIGINT` (loses leading zeros, rejects `+91…`).
- Has six tables (`1_comp_sales`, `1_comp_service`, `rating_comment`,
  `sales_prob`, `servive_prob` *(sic)*, `sb_prob`) with inconsistent column
  names and no primary keys.

The new code preserves all five user-facing actions while fixing the issues
above. See [`../docs/architecture.md`](../docs/architecture.md) for the
migration map (old table → new model).
