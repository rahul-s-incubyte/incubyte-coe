# Day 02 — Data Craftsperson CoE
## Python Craft: TDD, Code Smells & Refactoring

**Author:** Rahul Sahu  
**Date:** 31 December 2026  
**Exercise:** [Gilded Rose Refactoring Kata (Python)](https://github.com/emilybache/GildedRose-Refactoring-Kata)

## 1. Objective and concepts learned

Improve legacy Python code without changing its intended business behaviour by writing characterisation tests, refactoring incrementally, reviewing AI suggestions and using automated code-quality tools.

- **TDD (Red–Green–Refactor):** write a failing test, implement the simplest working solution, then improve the code while keeping tests green.
- **Characterisation testing:** capture existing behaviour before modifying legacy code.
- **AAA testing:** Arrange test data, Act by executing the function, Assert the expected result.
- **Refactoring:** change the internal structure without changing observable behaviour.
- **Data-driven design:** use dictionaries that map product types to the appropriate functions instead of deeply nested conditionals.
- **Code smells:** magic strings, magic numbers, duplicated code, long functions, complex conditionals and unclear naming.

> Make one small change, run the tests, review the diff and commit only when everything is green.

## 2. Repository setup

The kata was cloned into a temporary directory and its Python files copied into the existing CoE repository. This avoided creating a nested Git repository.

From the CoE repository root:

```powershell
mkdir day_02
cd day_02

$kata = Join-Path $env:TEMP "gilded-rose-kata"
git clone --depth 1 https://github.com/emilybache/GildedRose-Refactoring-Kata.git $kata
Copy-Item "$kata\python\*" . -Recurse
Copy-Item "$kata\GildedRoseRequirements.md" .
Copy-Item "$kata\LICENSE*" .

python -m pip install -r requirements.txt
python -m pip install ruff sqlfluff
```

The existing Python virtual environment was reused. The upstream licence was retained. Use a fresh temporary destination if the clone folder already exists.

### Key files

```text
day_02/
├── .gitignore
├── .sqlfluff
├── gilded_rose.py
├── GildedRoseRequirements.md
├── license.txt
├── pyproject.toml
├── requirements.txt
├── README.md
├── texttest_fixture.py
├── sql/
│   └── inventory_quality.sql
└── tests/
    ├── __init__.py
    ├── approvaltests_config.json
    ├── approved_files/
    ├── conftest.py
    ├── test_gilded_rose.py
    └── test_gilded_rose_approvals.py
```

### Initial test run and errors

| Error | Cause | Resolution |
| --- | --- | --- |
| `ModuleNotFoundError: approvaltests` | Missing dependency | Install `requirements.txt`. |
| `AssertionError: 'fixme' != 'foo'` | Intentionally failing upstream placeholder test | Replace it with meaningful characterisation tests, not change the production code. |

The `texttest_fixture.py` script can also simulate multiple days:

```powershell
python texttest_fixture.py 10
```

## 3. Business rules

Each item has a `name`, `sell_in` (remaining selling days) and `quality`. Calling `update_quality()` advances the inventory by one day.

| Item | Daily quality before expiry | Quality after expiry |
| --- | --- | --- |
| Normal | −1 | −2; never below 0 |
| Aged Brie | +1 | +2; maximum 50 |
| Backstage pass | +1 if SellIn > 10, +2 for 6–10 days, +3 for 1–5 days | 0 when the deadline passes; maximum 50 before expiry |
| Sulfuras | No change | No change; legendary quality 80 |

**Boundary rules:**

- SellIn decreases by 1 except for Sulfuras; negative SellIn means an item is already expired.
- The implementation applies expiry logic **after decrementing SellIn**. An item starting at SellIn = 0 crosses into expiry during that update.
- The original code does not reject invalid initial qualities. Adding exceptions would be a feature change, not pure refactoring.
- Conjured items are a new requirement and were deliberately deferred.

## 4. Manual/guided characterisation tests

The original production implementation was unchanged while tests were established. The following 12 scenarios were identified through manual reasoning and guided discussion.

| ID | Scenario | Initial SellIn | Initial quality | Expected SellIn | Expected quality |
| --- | --- | ---: | ---: | ---: | ---: |
| M01 | Normal item before expiry | 10 | 20 | 9 | 19 |
| M02 | Sulfuras with positive SellIn | 10 | 80 | 10 | 80 |
| M03 | Sulfuras with negative SellIn | -5 | 80 | -5 | 80 |
| M04 | Normal item at minimum quality | 5 | 0 | 4 | 0 |
| M05 | Expired normal item near quality floor | -2 | 1 | -3 | 0 |
| M06 | Aged Brie before expiry | 10 | 20 | 9 | 21 |
| M07 | Aged Brie at expiry boundary | 0 | 20 | -1 | 22 |
| M08 | Backstage pass: more than 10 days | 11 | 20 | 10 | 21 |
| M09 | Backstage pass: 6–10 days | 10 | 20 | 9 | 22 |
| M10 | Backstage pass: 1–5 days | 5 | 20 | 4 | 23 |
| M11 | Backstage pass: deadline reached | 0 | 20 | -1 | 0 |
| M12 | Backstage pass: already expired | -1 | 0 | -2 | 0 |

**Important observations:**

- Misspelling Sulfuras caused the item to follow normal-item logic, demonstrating the risk of magic strings.
- An already-expired Backstage pass should start with quality 0 in a realistic lifecycle scenario. The initially discussed input of (-1, 20) was corrected to (-1, 0).
- Both quality and SellIn are asserted to detect unintended changes.

Example using AAA:

```python
def test_backstage_pass_after_expiry(self):
    # Arrange
    item = Item("Backstage passes to a TAFKAL80ETC concert", -1, 0)
    gilded_rose = GildedRose([item])

    # Act
    gilded_rose.update_quality()

    # Assert
    self.assertEqual(-2, item.sell_in)
    self.assertEqual(0, item.quality)
```

## 5. AI-suggested test scenarios

After the manual phase, AI suggested three additional tests covering the maximum quality boundary.

| ID | Scenario | Initial SellIn | Initial quality | Expected SellIn | Expected quality |
| --- | --- | ---: | ---: | ---: | ---: |
| A01 | Aged Brie already at maximum quality | 5 | 50 | 4 | 50 |
| A02 | Expired Aged Brie near maximum | -1 | 49 | -2 | 50 |
| A03 | Backstage pass near maximum during triple increase | 5 | 49 | 4 | 50 |

| Test source | Scenarios |
| --- | ---: |
| Manual/guided | 12 |
| AI-suggested | 3 |
| **Total** | **15** |

The terminal reported **15 passing unit tests**. This baseline was committed before editing production code. The tables reconstruct our discussed scenarios; the actual test file is the authoritative record.

## 6. Incremental refactoring

Each step addressed a specific smell, preserved the existing business logic, and was checked using the test suite.

### Step 1 — Magic strings and numbers

Repeated product names and business-rule values were extracted into named constants.

```python
AGED_BRIE = "Aged Brie"
BACKSTAGE_PASS = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"

MAX_QUALITY = 50
MIN_QUALITY = 0
DOUBLE_INCREASE_THRESHOLD = 11
TRIPLE_INCREASE_THRESHOLD = 6
EXPIRY_THRESHOLD = 0
```

The two zero-valued constants represent different business rules. The exclusive thresholds 11 and 6 preserve the original comparisons.

### Step 2 — Duplicated code

Repeated quality changes were moved into reusable methods. The subsequent Ruff review helped combine the decrease checks.

```python
def _increase_quality(self, item):
    if item.quality < MAX_QUALITY:
        item.quality += 1

def _decrease_quality(self, item):
    if item.quality > MIN_QUALITY and item.name != SULFURAS:
        item.quality -= 1
```

These methods enforce quality boundaries and protect Sulfuras without repeating the logic.

### Step 3 — Long functions

The long `update_quality()` method was split into three focused responsibilities.

```python
def update_quality(self):
    for item in self.items:
        self._update_daily_quality(item)
        self._update_sell_in(item)
        self._apply_expiry_rules(item)
```

The main method now reads like an orchestrator, preserving the order of operations.

### Step 4 — Complex conditional chains

The Backstage-specific rules were extracted to `_update_backstage_quality()`. Daily quality and expiry decisions were then replaced by function dispatch tables.

```python
def _update_daily_quality(self, item):
    quality_handlers = {
        AGED_BRIE: self._increase_quality,
        BACKSTAGE_PASS: self._update_backstage_quality,
    }
    handler = quality_handlers.get(item.name, self._decrease_quality)
    handler(item)

def _apply_expiry_rules(self, item):
    if item.sell_in < EXPIRY_THRESHOLD:
        expiry_handlers = {
            AGED_BRIE: self._increase_quality,
            BACKSTAGE_PASS: self._reset_quality,
        }
        handler = expiry_handlers.get(item.name, self._decrease_quality)
        handler(item)
```

- Known special names map to their corresponding functions.
- Normal items use the default decrease function.
- Sulfuras is protected inside that default function.
- The `.get()` call returns a function reference, which is executed by `handler(item)`.

The original `Item` class was preserved. Conjured support was not introduced during refactoring.

### Refactoring and Git history

| Step | Commit message used/proposed in the session |
| --- | --- |
| Establish baseline | `test: establish Gilded Rose characterisation baseline` |
| Magic strings | `refactor: replace magic strings with named constants` |
| Magic numbers | `refactor: replace magic numbers with named constants` |
| Duplication | `refactor: extract duplicated quality increase logic` |
| Duplication | `refactor: extract duplicated quality decrease logic` |
| Long function | `refactor: split long update_quality method into focused methods` |
| Daily dispatch | `refactor: replace daily quality conditionals with dispatch table` |
| Expiry dispatch | `refactor: replace expiry conditionals with dispatch table` |
| AI review | `refactor: clarify quality reset intent based on AI review` |
| Python quality tools | `style: apply Ruff linting and formatting` |
| SQL quality tools | `style: configure SQLFluff with Snowflake dialect and format sample SQL` |

Use `git log --oneline -- .` from `day_02` to verify the actual history.

## 7. AI-assisted code review

**Tool:** GitHub Copilot in VS Code, used because Claude Code access was unavailable.

Copilot was asked to review the refactored implementation and existing tests, identify one remaining code smell, suggest a minimal behaviour-preserving improvement, explain risks and wait for approval.

### Accepted suggestion

**Before:**

```python
def _reset_quality(self, item):
    item.quality = item.quality - item.quality
```

**After:**

```python
def _reset_quality(self, item):
    item.quality = MIN_QUALITY
```

**Smell:** obscured intent through unnecessary arithmetic.

**Decision:** accepted because assigning the named minimum communicates the business rule directly and preserves the intended integer-quality behaviour. Non-integer or custom types could behave differently, so this is not a claim of equivalence for arbitrary inputs. Existing tests were retained and rerun.

## 8. Ruff — Python linting and formatting

Initially, Ruff reported **11 findings**, including 8 safe auto-fixes and 3 unsafe fixes requiring manual review.

| Rule | Issue | Count |
| --- | --- | ---: |
| UP009 | Redundant UTF-8 declaration | 3 |
| UP004 | Redundant inheritance from object | 1 |
| SIM102 | Nested if statements | 1 |
| UP031 | Old-style percentage formatting | 2 |
| I001 | Unsorted imports | 2 |
| UP010 | Redundant future import | 1 |
| FURB105 | Unnecessary empty string passed to print | 1 |

```powershell
ruff check . --fix
```

**Manual review:**

- Combined the nested conditions with `and`.
- Modernised the fixture's day display using an f-string.
- Preserved the protected `Item.__repr__()` method using a file-level Ruff exception, rather than changing it just to satisfy the linter.

```toml
[tool.ruff.lint.per-file-ignores]
"gilded_rose.py" = ["UP031"]
```

Other Ruff rules remain active for that file.

```powershell
ruff check .
ruff format .
ruff format --check .
python -m unittest -v
```

| Verification | Observed result |
| --- | --- |
| Ruff lint | All checks passed |
| Ruff format | 4 files reformatted, 4 unchanged |
| Format check | 8 files already formatted |
| Unit tests | 15 passed |

## 9. SQLFluff — Snowflake SQL linting and formatting

Created the configuration file `day_02/.sqlfluff`:

```ini
[sqlfluff]
dialect = snowflake
```

Created `sql/inventory_quality.sql` with an intentionally unformatted query.

**Before:**

```sql
select item_name,sell_in,quality from inventory_snapshots
qualify row_number() over(partition by item_name order by updated_at desc)=1;
```

The first lint reported **7 issues**: LT09 (SELECT targets, 1), LT01 (spacing, 5) and LT12 (trailing newline, 1).

```powershell
sqlfluff lint sql
sqlfluff fix sql
sqlfluff format sql
sqlfluff lint sql
```

**Example formatted result:**

```sql
SELECT
    item_name,
    sell_in,
    quality
FROM inventory_snapshots
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY item_name
    ORDER BY updated_at DESC
) = 1;
```

The SQLFluff exercise was reported complete. The query is an illustrative Snowflake example, not a query executed against a live database. Exact formatting may vary by configuration.

## 10. How to run the checks

From `day_02` with the virtual environment active:

```powershell
python -m unittest -v
python -m pytest -v
ruff check .
ruff format --check .
sqlfluff lint sql
```

Pytest also discovers function-based tests such as the supplied approval test. The recorded 15-test count is from unittest; the pytest total was not independently verified. Inspect approval-test output before approving any changed baseline.

For subsequent changes:

```powershell
git status
git add <relevant-files>
git --no-pager diff --cached --stat
git commit -m "refactor: describe the improvement"
git push
```

If Git displays `(END)`, press `q` to exit its pager.

## 11. Reflection — Data Engineering

Potential examples from my earlier Fabric and PySpark work:

| Code smell | Data Engineering example | Improvement |
| --- | --- | --- |
| Magic numbers | Hardcoded 2% record-count validation threshold | Named constant or configuration |
| Magic strings | Repeated source or layer names | Metadata-driven configuration |
| Duplicated code | Similar validation across Bronze, Silver and Gold | Reusable validation functions |
| Long functions | Ingestion, cleaning, transformation and loading in one method | Focused methods and orchestration |
| Complex conditionals | Different processing logic for source types | Source-to-handler dispatch table |
| Poor naming | Generic DataFrame names such as df1/df2 | Descriptive, intent-revealing names |

These are reflection examples, not confirmed defects in previously written code.

**Key learning:** establish a test safety net, change code incrementally, preserve business rules, and critically review both AI and automated linter suggestions.

## 12. Day 2 success criteria

- [x] Understand Red–Green–Refactor and common code smells.
- [x] Write characterisation tests before refactoring.
- [x] Cover 12 manual/guided scenarios and 3 AI-suggested boundary cases.
- [x] Establish 15 passing unit tests.
- [x] Refactor in small steps with green tests and descriptive commits.
- [x] Replace long conditional chains with data-driven design.
- [x] Run Ruff linting and formatting.
- [x] Run SQLFluff with the Snowflake dialect.
- [x] Review and accept a minimal AI refactoring suggestion.
- [x] Document learning and reflection.
- [ ] Repeat the AI review with Claude Code when access becomes available, if specifically required.

**Conclusion:** The Gilded Rose implementation was improved through characterisation testing, focused refactoring, descriptive Git commits and automated code-quality checks without intentionally changing its existing inventory rules.

**References:** [Upstream Kata](https://github.com/emilybache/GildedRose-Refactoring-Kata) · [Requirements](https://github.com/emilybache/GildedRose-Refactoring-Kata/blob/main/GildedRoseRequirements.md) · [Ruff](https://docs.astral.sh/ruff/) · [SQLFluff](https://docs.sqlfluff.com/)
