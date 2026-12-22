# How Inkmatch identifies a writing style

Why does a passage about a train score **zero distance** from a passage about a creek? Run the example below and follow the numbers from the input files to the final report. Then use the same method to investigate a wrong prediction on a full novel.

[Project overview](../README.md) · [Python source](../inkmatch.py) · [Tests](../tests/test_inkmatch.py) · [Report template](../report.html)

## 1. Run a prediction

Use Python 3.11 or later. Run these commands from the repository root. Everything runs locally with the standard library.

```powershell
python inkmatch.py --sample examples/mystery.txt --refs examples/references
```

```text
mystery (23 words)
     0.00  Field
   932.81  Diary
```

Read the [mystery passage](../examples/mystery.txt), [Field](../examples/references/Field.txt), and [Diary](../examples/references/Diary.txt). Both the mystery passage and Field contain 23 words. They use the same counts for every word Inkmatch tracks. The words *train* and *creek* contribute to the total length, but neither has its own feature.

| Tracked word | Mystery count | Field count | Rate per 1,000 in both |
|---|---:|---:|---:|
| the | 4 | 4 | 173.91 |
| we | 3 | 3 | 130.43 |
| and | 2 | 2 | 86.96 |
| at | 1 | 1 | 43.48 |
| by | 1 | 1 | 43.48 |
| for | 1 | 1 | 43.48 |
| our | 1 | 1 | 43.48 |

All other tracked words have zero counts in both passages. A perfect score here means the **measured profiles** match. It tells us nothing about whether the same person wrote both passages.

## 2. Follow the Python execution

```mermaid
flowchart TD
    A["main parses arguments"] --> B{"Input mode"}
    B -->|Custom| C["Read sample and references"]
    B -->|Book| D["benchmark reads ZIP"]
    C --> E["profile each reference"]
    D --> E
    E --> F["compare profiles the sample and ranks references"]
    F --> G["Print ranking or JSON"]
    F --> H["Optionally render HTML"]
```

Start at the bottom of [inkmatch.py](../inkmatch.py). The guard `if __name__ == "__main__":` calls `main()` when the file runs as a script. Importing the module lets tests and experiments call its functions without starting the command-line interface.

| Python component | Job in Inkmatch |
|---|---|
| Module docstring and `argparse` | Supply the help description and parse options |
| `Path` | Find files, extract names, and read or write text |
| `ZipFile` and `BadZipFile` | Read the chapter archive and report invalid archives |
| `re` and `Counter` | Extract words and count occurrences |
| `json` | Serialize the nested result for other programs and the browser |

Run `python inkmatch.py --help` to see the available options. Choose either `--book` or `--sample`. The check `bool(args.sample) != bool(args.refs)` rejects supplying just one member of the sample/reference pair.

In custom mode, `sorted(args.refs.glob("*.txt"))` finds text files directly inside the directory. The file stem supplies its label. The program checks `samefile()` to prevent the sample from matching itself. A copy under a different filename can still leak into the reference set, so check the contents too.

## 3. Turn a passage into numbers

The uppercase name `WORDS` marks a constant by convention. Calling `.split()` on a multiline string makes a list of 104 common words, including pronouns, articles and conjunctions. Choosing measurements by hand is called **feature engineering**. These words can capture writing habits across topics, though narrator and genre can influence them too.

Open Python with `python` and try the following blocks in the same session.

```python
from inkmatch import TOKEN, WORDS, profile

text = "The cat and the dog."
clean = text.casefold().replace("’", "'")
print(TOKEN.findall(clean))  # ['the', 'cat', 'and', 'the', 'dog']
size, rates = profile(text)
print(size, len(rates), rates["the"], rates["and"])  # 5 104 400.0 200.0
```

### Tokenization

Case folding makes uppercase and lowercase comparable. Replacing curly apostrophes lets the same pattern handle both forms. The compiled regular expression is reusable.

```python
r"[^\W\d_]+(?:'[^\W\d_]+)*"
```

| Part | How to read it |
|---|---|
| `r"..."` | Python passes the backslashes through to the regex engine. |
| `[^\W\d_]` | Keep word characters except decimal digits and underscores. For ordinary English prose this captures letters. |
| `+` | Match one or more consecutive characters. |
| `(?:'[^\W\d_]+)*` | Allow zero or more apostrophe-led parts without capturing them separately. |

The token `it's` stays whole, so it contributes nothing to the count of `it`. A hyphen splits a word into separate tokens. This choice affects both counts and the denominator.

### Counting and normalization

Here is the core of `profile()` expanded into a loop for valid input.

```python
from collections import Counter

tokens = Counter(TOKEN.findall(clean))
size = tokens.total()
expanded = {}
for word in WORDS:
    expanded[word] = 1000 * tokens[word] / size
assert expanded == rates
```

A missing key in a Counter returns zero. The actual function checks for empty input and uses `any(tokens[w] for w in WORDS)` to ensure at least one tracked word occurs. The generator stops as soon as it finds a positive count. Unsuitable input raises `ValueError`.

The dictionary comprehension builds the same mapping as the loop. The function returns a tuple, which the assignment `size, rates = profile(text)` unpacks into two variables.

**Why divide by total words?** A book containing 500 instances of *the* in 10,000 words and a book containing 5,000 in 100,000 both use *the* 50 times per thousand. Normalization makes their rates comparable. Short passages still give unstable estimates.

Think of the dictionary as a vector with 104 named coordinates. To see them in a fixed order, use `[rates[w] for w in WORDS]`. The rates can sum to less than 1,000 because the denominator includes untracked words.

## 4. Rank the references

`compare(label, text, references)` requires at least two reference profiles. Try this miniature example.

```python
from inkmatch import compare

refs = {"A": profile("we sing"), "B": profile("they sing")}
result = compare("mystery", "they walk", refs)
for row in result["ranking"]:
    print(row["author"], row["distance"])
# B 0.0
# A 1000.0
```

| Feature | Mystery | A | B | Gap to A | Gap to B |
|---|---:|---:|---:|---:|---:|
| we | 0 | 500 | 0 | 500 | 0 |
| they | 500 | 0 | 500 | 500 | 0 |
| All remaining features | 0 | 0 | 0 | 0 | 0 |
| **Total distance** | | | | **1,000** | **0** |

Inkmatch uses **Manhattan distance**, also called L1 distance. For each word, subtract the reference rate from the mystery rate, take the absolute value and sum the gaps. Absolute values prevent differences in opposite directions from canceling.

```python
for author, (length, ref) in refs.items():
    gaps = {w: abs(result["rates"][w] - ref[w]) for w in WORDS}
    print(author, length, sum(gaps.values()))
```

The loop unpacks the dictionary key and the nested pair returned by `profile()`. Each candidate becomes a row containing its name, length, distance and rates. The program appends rows to a list and then sorts it in place.

```python
ranking = result["ranking"]
ranking.sort(key=lambda row: (row["distance"], row["author"]))
```

The lambda returns a pair of sorting keys. The smaller distance comes first. Alphabetical order resolves exact ties for reproducibility. A tied winner has no numerical advantage.

This is a **one-nearest-neighbor classifier** with hand-selected features. It stores examples and chooses the closest one. There are no trained neural weights. The distance is neither a probability nor a universal confidence score. Even if the true author is absent, someone will rank first.

### Experiment with one edit

Predict what happens if the first *We* in the mystery passage becomes *I*. Then run this experiment without editing any files.

```python
from pathlib import Path

sample = Path("examples/mystery.txt").read_text(encoding="utf-8")
refs = {p.stem: profile(p.read_text(encoding="utf-8"))
        for p in Path("examples/references").glob("*.txt")}
edited = sample.replace("We", "I", 1)
for row in compare("edited", edited, refs)["ranking"]:
    print(row["author"], round(row["distance"], 2))
# Field 86.96
# Diary 845.85
```

Two coordinates change. The *we* rate drops by 1,000/23 and the *I* rate rises by the same amount. Field's distance increases by 2,000/23, or about 86.96.

## 5. Investigate the book challenge

If you have the second-edition companion ZIP, put it one level above this repository and leave it compressed. The archive and novels are excluded from this project.

```powershell
python inkmatch.py --book ../additional_book_files.zip --html challenge.html
```

Without the ZIP, open [the precomputed demo](demo.html) locally in a browser and choose **unknown2**.

The `benchmark()` function opens the ZIP with a context manager so Python closes it even if an error occurs. Its nested `read()` function accesses that archive, decodes UTF-8 bytes with optional byte order mark handling, and joins the whitespace-separated items after the first 1,000. This reduces front matter but can discard opening prose. Custom files skip this trimming step.

The `AUTHORS` dictionary maps display names to file stems. A comprehension builds the known profiles. Then `enumerate(AUTHORS, 1)` supplies the numbers for filenames such as `unknown1`. The program attaches each expected author **after** scoring to avoid using the answer in the prediction. Changing dictionary order can break the answer key.

### Distances to all four references

| Sample | Actual author | Doyle | Dickens | Austen | Twain |
|---|---|---:|---:|---:|---:|
| The Sign of the Four | Doyle | **90.35** | 134.18 | 195.21 | 163.48 |
| A Tale of Two Cities | Dickens | **80.21** | 120.22 | 160.88 | 132.22 |
| Emma | Austen | 197.37 | 197.00 | **81.84** | 233.97 |
| Adventures of Huckleberry Finn | Twain | 238.43 | 200.01 | 300.59 | **155.89** |

The smallest number in each row wins. The classifier got three of four right, or 75% on these books. One changed prediction would move the score by 25 percentage points. A larger independent test set is needed to estimate performance on new novels.

### Why did Dickens lose?

For *A Tale of Two Cities*, Doyle won by 120.22 − 80.21 = **40.01 points**. To explain that lead, take each word's gap to the runner-up and subtract its gap to the winner.

| Use of “I” | Rate per 1,000 | Absolute gap from mystery |
|---|---:|---:|
| Mystery, *A Tale of Two Cities* | 14.24 | 0 |
| Doyle, *A Study in Scarlet* | 20.16 | 5.92 |
| Dickens, *Great Expectations* | 34.82 | 20.58 |

The word *I* gave Doyle 20.58 − 5.92 = **14.66 points**. The word *the* added 14.21. Together they explain about 72% of the net lead.

Narrative perspective is a possible confounding variable. Pip narrates *Great Expectations* in the first person, while *A Tale of Two Cities* primarily uses the third person. To test that explanation, collect several novels per author, group them by perspective and compare predictions on held-out books. Keep chapters from the same novel together when splitting the data.

## 6. Read the report and export the data

```powershell
python inkmatch.py --sample examples/mystery.txt --refs examples/references --html result.html
Start-Process ./result.html
python inkmatch.py --sample examples/mystery.txt --refs examples/references --json
```

Use a fresh HTML filename each time. Opening the file in mode `"x"` prevents overwrites. Invalid text, missing archive entries, bad ZIP files and filesystem errors become command-line errors.

The JSON output is a list. Each result contains `sample`, `words`, `rates` and `ranking`. Benchmark results also include `expected`. The first row in `ranking` is the predicted match. Look at `result["ranking"][0]["author"]` in the earlier Python example.

In `render()`, `Path(__file__).with_name("report.html")` finds the template beside the script. Python serializes the data with `json.dumps()`, escapes literal less-than signs as `\u003c` so embedded labels cannot terminate the script element, and replaces the `__DATA__` placeholder. The report contains labels and aggregate statistics. Review them before sharing.

HTML defines the structure, CSS styles the layout, and JavaScript redraws the chart and table when a sample is selected. Look for these lines in [report.html](../report.html).

```javascript
const gap=(w,x)=>Math.abs(r.rates[w]-x.rates[w]);
const edge=w=>gap(w,second)-gap(w,first);
```

A positive edge favors the winner. A negative edge favors the runner-up. Summing **all** edges gives the net lead before rounding. The display filters for positive values, sorts them from largest to smallest and shows up to six. Their sum can exceed the net lead because the table leaves out opposing evidence.

## 7. Check the implementation

```powershell
python -m doctest inkmatch.py
python -m unittest discover -s tests -v
```

The doctest runs the example in the function's docstring. The [nine automated tests](../tests/test_inkmatch.py) check the following properties.

| Test | What it checks |
|---|---|
| `test_rates` | Case and apostrophe normalization preserve the intended counts. |
| `test_empty` | Empty, numeric and untracked input raise an error. |
| `test_length_invariance` | Repeating a passage preserves relative frequencies. |
| `test_distance` | A two-word example yields distances of 0 and 1,000. |
| `test_tie` | Identical scores sort alphabetically. |
| `test_too_few_references` | An empty reference set is rejected. |
| `test_report_escapes_markup` | A sample label containing markup stays inside the data. |
| `test_labels_do_not_control_predictions` | A synthetic ZIP with misleading labels still produces text-based predictions. |
| `test_command_line` | A separate process produces JSON and HTML and refuses an overwrite. |

The [GitHub Actions workflow](../.github/workflows/tests.yml) runs both commands on pushes and pull requests across Python 3.11, 3.12, 3.13 and 3.14. Passing the suite confirms the checked behavior. Measuring accuracy on unseen books requires a separate evaluation.

## 8. Practice and extend the project

Before editing the code, try explaining why two different passages can tie, why repeating a passage preserves its rates, and why the Dickens error might persist even if every test passes.

| Exercise | How to check your work |
|---|---|
| Add five tracked words | Confirm there are 109 distinct features and compare the new rankings with the original runs. |
| Calculate benchmark accuracy | Count rows whose first author equals the expected author. Skip custom samples without an answer key. |
| Implement Euclidean distance | Take the square root of the sum of squared gaps. The two 500-point gaps above should give about 707.11. Update report explanations because the existing additive edges assume Manhattan distance. |
| Build a confusion matrix | Put actual authors in rows and predictions in columns. The original matrix should have a total of four, three on the diagonal and one in the Dickens row under Doyle. |
| Support multiple books per author | Keep test novels separate and compare nearest-book predictions with predictions based on mean author profiles. |

### A learning path from here

1. **Python foundations.** Rebuild the frequency calculation with a loop and a comprehension, then test both against the same input.
2. **Numerical computing.** Use NumPy arrays in a fixed word order. Verify that the sum of absolute differences reproduces every original distance.
3. **Classical machine learning.** Collect more labeled books. Compare nearest neighbors with logistic regression on identical data splits.
4. **Natural language processing.** Add character or word n-grams to capture local order. Fit any learned vocabulary on training data alone.
5. **Neural networks.** With enough independent examples, train a small PyTorch classifier and compare its held-out errors with the baseline.
6. **Transformers.** Explore contextual embeddings and test whether changes in topic or narrator affect the predictions.
7. **Deployment.** Package the classifier behind an API, record the feature set and model version, and monitor changes in input quality.

Keep the original scores as a baseline. Once you use the four novels to choose improvements, reserve fresh books for the final evaluation.
