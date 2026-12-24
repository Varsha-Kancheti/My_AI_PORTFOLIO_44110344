# AI-Assisted Coding and Debugging Example

## Task
Practise debugging a Python function that finds the length of the last word. This is a learning example related to string problems practised during coding preparation; it is not part of the AI-28 application.

## Buggy code
```python
def length_of_last_word(s):
    return len(s.split(" ")[-1])
```

## Bug found
Splitting only on one literal space can leave an empty final item when the input ends with spaces.

- Input: `"Hello World  "`
- Expected: `5`
- Buggy result: `0`

## Corrected code
```python
def length_of_last_word(s):
    words = s.split()
    return len(words[-1]) if words else 0
```

Calling `split()` without an argument treats consecutive whitespace as separators and ignores leading/trailing whitespace. The conditional also handles empty or whitespace-only input, although the usual coding challenge guarantees at least one word.

## Test examples (expected outcomes, not claimed as an executed test run)
| Input | Expected |
|---|---:|
| `"Hello World"` | 5 |
| `"   fly me   to   the moon  "` | 4 |
| `"luffy is still joyboy"` | 6 |
| `"Hello   "` | 5 |
| `""` | 0 |

## What I learned
A useful AI debugging workflow is to provide a minimal failing example, expected and actual outputs, request a small correction, then run edge-case tests locally. A suggested fix should not be called verified until it has actually been tested.
