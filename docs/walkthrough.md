# How Inkmatch scores a writing sample

[Back to the README](../README.md) · [Python source](../inkmatch.py) · [Jump to the Python experiment](#change-one-word-in-python)

A train trip and a hike get a distance of **0.00**. Change just one word and the distance jumps to **86.96**. You can work out both scores with a pencil, then check them in Python.

## Read the two passages

Here’s the [mystery passage](../examples/mystery.txt). Count how often it uses **we**.

> **We** closed the gate and **we** took our seats by the window. At noon **we** checked the clock and waited for the train.

Now count **we** in [Field](../examples/references/Field.txt), one of the two reference texts.

> **We** carried the maps and **we** followed the creek. At dusk **we** left our packs by the bridge and waited for the others.

Each passage contains 23 words. Both use *we* three times. Inkmatch counts *We* and *we* together and ignores the periods.

## Turn counts into rates

Suppose we copied Field twice into one file. It would contain six instances of *we* in 46 words. The count doubled, but the writing pattern stayed the same.

To compare texts of different lengths, Inkmatch measures how often a word appears **per 1,000 words**. This is called *normalization*.

$$
\text{Rate} = \frac{\text{Occurrences of the word}}{\text{Total words in the passage}} \times 1000
$$

| Passage | Count of *we* | Total words | Rate per 1,000 |
|---|---:|---:|---:|
| Mystery | 3 | 23 | 130.43 |
| Field | 3 | 23 | 130.43 |
| Field repeated twice | 6 | 46 | 130.43 |
| [Diary](../examples/references/Diary.txt) | 0 | 22 | 0.00 |

The number 130.43 expresses a rate. The original passage still contains just three instances of *we*.

Inkmatch calculates a rate for each of 104 common words. Together, the rates form a **profile**. In machine learning, each measurement is a *feature*, and the ordered list of measurements is a *vector*.

Words such as *train* and *creek* count toward the total length. Neither has its own rate in the profile. That’s how two passages about different topics can look alike to Inkmatch.

## Add up the differences

For each tracked word, subtract the two rates and take the absolute value. This gives the size of the gap regardless of which text uses the word more often.

| Word | Mystery rate | Field rate | Gap |
|---|---:|---:|---:|
| the | 173.91 | 173.91 | 0 |
| we | 130.43 | 130.43 | 0 |
| and | 86.96 | 86.96 | 0 |
| at, by, for, our (each) | 43.48 | 43.48 | 0 |
| Remaining 97 words (each) | 0 | 0 | 0 |
| **Total distance** | | | **0.00** |

Adding all 104 gaps gives the **Manhattan distance**, also called L1 distance.

$$
D = \sum_{i=1}^{104} |s_i - r_i|
$$

Read this as “for every word, add the gap between its sample rate and its reference rate.” The letter $i$ identifies the word, $s_i$ is its sample rate, and $r_i$ is its reference rate.

### Where does Diary’s 932.81 come from?

Diary starts with “I thought I knew the route.” It uses *I* three times and *we* zero times. The mystery passage does the reverse. Both differences increase the distance.

| Word | Mystery | Diary | Absolute gap |
|---|---:|---:|---:|
| we | 130.43 | 0.00 | 130.43 |
| I | 0.00 | 136.36 | 136.36 |
| the | 173.91 | 45.45 | 128.46 |
| All other words combined | | | 537.55 |
| **Total** | | | **932.81** |

Inkmatch keeps full precision until it displays the result. Adding rounded rows by hand can differ by 0.01.

Field wins because 0.00 is smaller than 932.81. Choosing the closest stored example is called **one-nearest-neighbor classification**. If two distances are equal, Inkmatch lists the labels alphabetically. Neither candidate has a numerical advantage in a tie.

## Change one word in Python

Replace the first *We* in the mystery passage with *I*. Before running the code, predict which word rates will change.

1. The passage still has 23 words.
2. The count of *we* drops from three to two. Its rate falls by 1,000 ÷ 23.
3. The count of *I* rises from zero to one. Its rate rises by the same amount.

Both changes move the passage away from Field. Taking absolute values keeps the two changes from canceling out.

$$
D = \frac{1000}{23} + \frac{1000}{23} = \frac{2000}{23} \approx 86.96
$$

### Why one edit changes two rates

```mermaid
flowchart TD
    A["Replace the first We with I in 23 words"]
    A --> B["We drops from 3 uses to 2"]
    A --> C["I rises from 0 uses to 1"]
    B --> D["Rate falls by 43.48 per 1,000"]
    C --> E["Rate rises by 43.48 per 1,000"]
    D --> F["Add the absolute gaps"]
    E --> F
    F --> G["Distance to Field rises from 0 to 86.96"]
```

### Run the experiment

To check the prediction, open a terminal in the folder containing `inkmatch.py`, type `python`, and paste this complete example. It changes a string in memory and leaves the files untouched.

```python
from pathlib import Path
from inkmatch import compare, profile

sample = Path("examples/mystery.txt").read_text(encoding="utf-8")
folder = Path("examples/references")
refs = {}
for path in folder.glob("*.txt"):
    refs[path.stem] = profile(path.read_text(encoding="utf-8"))

edited = sample.replace("We", "I", 1)
for label, text in [("Original", sample), ("Edited", edited)]:
    result = compare(label, text, refs)
    for row in result["ranking"]:
        print(label, row["author"], round(row["distance"], 2))

```

Press Enter on a blank line to finish the loop. You should see the following output.

```text
Original Field 0.0
Original Diary 932.81
Edited Field 86.96
Edited Diary 845.85
```

Field still wins. The change moved the sample closer to Diary by the same amount it moved away from Field. A single edit has a large effect because the passage is so short.

To inspect the original word rates in the same Python session, run this snippet.

```python
size, rates = profile(sample)
print(size, len(rates), round(rates["we"], 2))
# 23 104 130.43
```

The three numbers are the total words, the number of tracked words, and the rate for *we*. Type `exit()` to return to the terminal.

## Why Doyle outranked Dickens

Open [demo.html](demo.html) in a browser from your downloaded copy and select **A Tale of Two Cities**. Charles Dickens wrote the novel. Inkmatch picked Arthur Conan Doyle.

The four columns below show distances to each author’s reference book. Read across each row. The **smallest number** wins.

| Mystery book | Doyle | Dickens | Austen | Twain |
|---|---:|---:|---:|---:|
| The Sign of the Four | **90.35** | 134.18 | 195.21 | 163.48 |
| A Tale of Two Cities | **80.21** | 120.22 | 160.88 | 132.22 |
| Emma | 197.37 | 197.00 | **81.84** | 233.97 |
| Adventures of Huckleberry Finn | 238.43 | 200.01 | 300.59 | **155.89** |

For *A Tale of Two Cities*, Doyle led Dickens by **120.22 − 80.21 = 40.01 points**. Where did that lead come from?

### Read the Edge column

In the report, **Edge** tells you how much one word helped the winner beat the runner-up. Start with *I*.

| Book | Rate of *I* per 1,000 | Gap from the mystery book |
|---|---:|---:|
| Mystery — *A Tale of Two Cities* | 14.24 | — |
| Doyle — *A Study in Scarlet* | 20.16 | 5.92 |
| Dickens — *Great Expectations* | 34.82 | 20.58 |

Subtract the winner’s gap from the runner-up’s gap. For *I*, that gives **20.58 − 5.92 = 14.66 points** in Doyle’s favor. The word *the* added another 14.21 points. Together, these two words account for about 72% of the 40.01-point lead.

The report shows up to six words that favor the winner. Other words may favor the runner-up, so the displayed values can add up to more than the final lead. To recover the exact lead, include positive and negative contributions from all 104 words before rounding.

### From prediction to evaluation

Inkmatch chooses the closest reference before it checks the answer. The book challenge supplies the true author, so we can see where the prediction went wrong.

```mermaid
flowchart TD
    A["Count words and normalize the rates"] --> B["Compare the sample with each reference"]
    B --> C["Choose the nearest reference"]
    C --> D{"Is the true author known?"}
    D -->|No| E["Leave accuracy unscored"]
    D -->|Yes| F{"Does the prediction match?"}
    F -->|Yes| G["Count a correct prediction"]
    F -->|No| H["Inspect the words behind the error"]
    H --> I["Test an explanation on new books"]
```

### What could explain the mistake?

Pip tells *Great Expectations* in the first person. *A Tale of Two Cities* mostly uses third-person narration. That difference could explain why the two Dickens books use *I* at different rates.

To test this idea, compare several books per author and group them by narrative perspective. Keep entire novels aside for testing so chapters from the same book cannot appear on both sides of the comparison.

Inkmatch got three of four predictions right. One changed result would move the score by 25 percentage points. The 75% figure describes this exercise alone.

## Find the math in the code

### How the program runs

Both input modes use the same scoring functions. The `--html` flag saves a report in addition to whichever output you choose for the terminal.

```mermaid
flowchart TD
    A["main() reads the arguments"] --> B{"Which input?"}
    B -->|Custom files| C["Read the sample and references"]
    B -->|Book archive| D["benchmark() reads the novels"]
    C --> E["profile() builds reference profiles"]
    D --> E
    E --> F["compare() profiles the sample and ranks the references"]
    F --> G{"Save HTML?"}
    G -->|Yes| H["render() builds the page"]
    H --> I{"Print JSON?"}
    G -->|No| I
    I -->|Yes| J["Print JSON"]
    I -->|No| K["Print the ranking"]
```

### Read the scoring expressions

Start with `profile()` and `compare()` in [inkmatch.py](../inkmatch.py). These two functions do the counting and scoring.

| Python expression | What it does |
|---|---|
| `size, rates = profile(text)` | Unpacks the word count and the dictionary of 104 rates. |
| `1000 * tokens[w] / size` | Converts the count for word `w` to a rate per 1,000. |
| `abs(rates[w] - ref[w])` | Finds one word’s gap. |
| `sum(gaps.values())` | Adds the gaps to get the distance. |
| `result["ranking"][0]["author"]` | Reads the first label in the sorted ranking. |

<details>
<summary>How does Python decide what counts as a word?</summary>

The program uses `casefold()` to ignore capitalization and replaces curly apostrophes with straight ones. The regular expression below extracts words, a step called *tokenization*.

```python
r"[^\W\d_]+(?:'[^\W\d_]+)*"
```

The first part matches a run of letters in ordinary English prose. The second allows apostrophes followed by more letters. That keeps `it's` together, so it contributes nothing to the count of `it`. A hyphen splits a word into two tokens.

`Counter` counts each token and returns zero for missing words. Its `total()` includes untracked words. If the text is empty or contains no tracked word, `profile()` raises `ValueError`.

</details>

<details>
<summary>How do files become a ranking?</summary>

The guard `if __name__ == "__main__":` starts `main()` when you run the script. Importing the functions for the experiment skips the command-line interface.

- **Custom files.** Use `--sample` and `--refs` together. Inkmatch reads each `.txt` file directly inside the reference folder. The filename without its extension becomes the label. The program rejects the sample itself as a reference, but a separate copy can still slip through.
- **Book challenge.** With `--book`, `benchmark()` reads the chapter 11 files from the ZIP and skips the first 1,000 whitespace-separated items in each. It uses the order of `AUTHORS` to pair numbered samples with expected answers. Changing that order can break the answer key.

Both paths build profiles for at least two references. The program scores the sample before attaching any expected answer. It sorts by distance first and label second.

</details>

<details>
<summary>How do JSON and HTML use the scores?</summary>

The `--json` option prints a list of results. Each includes the sample label, total word count, rates, and ranking. Book results also include the expected author.

The `--html` option calls `render()`. Python converts the results to JSON, escapes literal less-than signs so labels cannot close the script element, and inserts the data into [report.html](../report.html). JavaScript redraws the chart and calculates each word’s edge when you select a sample.

The report works offline. File mode `"x"` prevents the program from overwriting an existing report.

</details>

## Check your understanding

Run these commands from the terminal in the project folder.

```powershell
python -m doctest inkmatch.py
python -m unittest discover -s tests -v
```

The first command checks the example inside `profile()`. The [nine unit tests](../tests/test_inkmatch.py) cover counting, invalid inputs, repeated passages, distances, ties, report safety, answer labels, and command-line behavior. They can all pass while Inkmatch still mistakes Dickens for Doyle. They check whether the program applies its rules correctly. The book challenge asks how well those rules identify an author.

### How GitHub checks changes

The [test workflow](../.github/workflows/tests.yml) starts one job for each Python version. Each job runs the same two commands shown above.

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

### Five exercises

| Try this | Check your answer |
|---|---|
| Add five new words to `WORDS`. | Confirm there are 109 unique entries and see which scores change. |
| Calculate accuracy from the book results. | Compare each first-place label with `expected`. You should get 3 out of 4. |
| Build a confusion matrix, a table of actual versus predicted authors. | Put actual authors in rows and predictions in columns. Three entries fall on the diagonal. The fourth belongs in the Dickens row and Doyle column. |
| Replace Manhattan distance with Euclidean distance. | Square the gaps, add them, and take the square root. The edited Field example should score about 61.49. Revisit the report because its current word contributions assume Manhattan distance. |
| Use several reference books per author. | Compare the closest individual book with each author’s average profile. Test both methods on the same unseen novels. |

For a longer project, reproduce the scores with NumPy, then compare different classifiers on the same books. Try tracking pairs of adjacent words to capture word order. Keep a fresh set of novels for the final evaluation so you can tell whether any improvement carries over.

AI helped generate the flowcharts in this walkthrough.

[Return to the quick start](../README.md#try-the-example)
