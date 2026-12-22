# Inkmatch

Inkmatch compares an English writing sample with texts you choose. It ranks the closest matches and shows which words influenced the result.

It measures how often writers use 104 common words such as *the*, *we*, and *and*. **A lower score means a closer match.** Even if the actual author is missing, Inkmatch will still rank the available texts.

**Python 3.11 or later** · Runs offline · No packages to install

[Try the example](#try-the-example) · [Compare your own texts](#compare-your-own-texts) · [Follow the math and Python](docs/walkthrough.md)

## Try the example

Keep `template.html` beside `inkmatch.py`. The program reads this template and writes a separate report to the filename you pass to `--html`.

Open a terminal in the folder that contains `inkmatch.py`. Run this command to compare a mystery passage with two writing samples.

```powershell
python inkmatch.py --sample examples/mystery.txt --refs examples/references --html result.html
```

You should see this ranking in the terminal.

```text
mystery (23 words)
     0.00  Field
   932.81  Diary
```

**Why did Field score zero?** The [mystery passage](examples/mystery.txt) describes a train trip. [Field](examples/references/Field.txt) describes a hike. Both use *we* three times in 23 words, and the rates for all 103 other tracked words match too. A zero score means the measured patterns match. It cannot establish who wrote the passages.

Open `result.html` in a browser. The shortest bar shows the closest match. The table below it explains which words helped Field beat [Diary](examples/references/Diary.txt).

> To run the example again, choose a new HTML filename or leave off `--html result.html`. Inkmatch protects existing reports from being overwritten.

## How Inkmatch finds a match

Inkmatch applies the same word-counting rules to the mystery passage and every reference. It then compares each reference with the mystery passage.

```mermaid
flowchart TD
    A["Mystery passage"] --> C["Split each text into words"]
    B["Reference texts"] --> C
    C --> D["Calculate rates for 104 common words"]
    D --> E["Add up the word rate gaps for each reference"]
    E --> F["Rank references by smallest distance"]
    F --> G["Show the closest match"]
    F --> H["Explain the lead in the optional HTML report"]
```

[Follow a prediction step by step](docs/walkthrough.md#change-one-word-in-python) to see why editing one word changes two rates.

## Compare your own texts

1. Save the unknown text as `mystery.txt` beside `inkmatch.py`.
2. Create a folder called `references` beside it. Put at least two UTF-8 text files inside, such as `Austen.txt` and `Dickens.txt`. Inkmatch uses the filenames as labels.
3. Keep the mystery text and any copies outside `references`. Run the command below.

```powershell
python inkmatch.py --sample mystery.txt --refs references --html comparison.html
```

Use long passages of similar length when possible. Remove headers and publisher notes consistently. Inkmatch reads custom files in full, so repeated boilerplate can influence the ranking.

| If you want to… | Use this option |
|---|---|
| See just the ranking | Omit `--html comparison.html` |
| Save the rankings and word rates as JSON | Add `--json > scores.json` |
| See every option | Run `python inkmatch.py --help` |

Reports contain file labels and word statistics. Review them before sharing.

## See how Inkmatch did on four novels

After downloading the repository, open [docs/demo.html](docs/demo.html) in a browser. The demo includes the results, so you can explore them without Python or the original books.

Each author had one reference novel and one different novel to identify. Inkmatch matched **three of the four** correctly.

| Test novel | Actual author | Closest match | Distance |
|---|---|---|---:|
| The Sign of the Four | Doyle | Doyle | 90.35 |
| A Tale of Two Cities | Dickens | **Doyle** | 80.21 |
| Emma | Austen | Austen | 81.84 |
| Adventures of Huckleberry Finn | Twain | Twain | 155.89 |

The wrong prediction had the lowest distance in the table. That’s a good reason to treat distance as a measure of similarity, never as a probability. Four books are too few to estimate accuracy on new texts.

Select **A Tale of Two Cities** in the demo, then [see why Doyle outranked Dickens](docs/walkthrough.md#why-doyle-outranked-dickens).

<details>
<summary>Reproduce the book challenge</summary>

Leave the second-edition companion archive compressed. Put `additional_book_files.zip` one folder above the repository and run this command from the repository root.

```powershell
python inkmatch.py --book ../additional_book_files.zip --html challenge.html
```

Inkmatch skips the first 1,000 whitespace-separated items in each chapter 11 text to reduce introductory material. This can also remove opening prose.

</details>

## Explore the code

- [Walkthrough](docs/walkthrough.md) — calculate a score by hand, change one word in Python, and interpret the result.
- [Python source](inkmatch.py) — read the files, count words, and rank the matches.
- [Report template](template.html) — see how the browser explains the ranking.
- [Tests](tests/test_inkmatch.py) — check the calculations and command-line behavior.

Run both checks locally with the following commands. [See how GitHub runs them on Python 3.11 through 3.14](.github/workflows/README.md).

```powershell
python -m doctest inkmatch.py
python -m unittest discover -s tests -v
```

## Project background

Chapter 11 of *Learn AI-Assisted Python Programming*, second edition, by Leo Porter and Daniel Zingaro (Manning), inspired this project. Inkmatch runs locally without an AI service. The repository excludes the book, publisher code, and companion texts.

AI helped generate the flowcharts in this README and the [walkthrough](docs/walkthrough.md). It also helped style [demo.html](docs/demo.html) and [template.html](template.html).
