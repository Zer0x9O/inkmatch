# How GitHub checks changes

The [Tests workflow](tests.yml) runs when you push a commit or open or update a pull request. It checks Inkmatch on four Python versions so you can spot changes that work on one version but fail on another.

```mermaid
flowchart TD
    A["Push or pull request"] --> B["GitHub Actions starts four jobs"]
    B --> C["Python 3.11"]
    B --> D["Python 3.12"]
    B --> E["Python 3.13"]
    B --> F["Python 3.14"]
    C --> G["Run the doctest and unit tests in each job"]
    D --> G
    E --> G
    F --> G
    G --> H{"Did all four jobs pass?"}
    H -->|Yes| I["Checks passed"]
    H -->|No| J["Open the failed job to inspect its log"]
```

## Run the checks locally

From the folder containing [inkmatch.py](../../inkmatch.py), run both commands.

```powershell
python -m doctest inkmatch.py
python -m unittest discover -s tests -v
```

The first command checks the example in `profile()`. The second runs the [unit tests](../../tests/test_inkmatch.py), including checks for word counts, distance calculations, and report generation.

## If a check fails

Open the failed job in GitHub Actions and look for the first failing test. Note the Python version, then rerun that command locally with the same version. For example, if a rate is 50 instead of 500, check that `profile()` scales counts to 1,000 words.

AI helped generate this flowchart.

[Back to the walkthrough](../../docs/walkthrough.md#check-your-understanding)
