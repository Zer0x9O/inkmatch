# Inkmatch

**Can everyday words tell two novelists apart?** Inkmatch compares writing samples using 104 common English words. It ranks the closest matches and shows which words tipped the result.

Python 3.11+ · Standard library only · Runs offline

[Read the Python walkthrough](docs/walkthrough.md) to trace a prediction, investigate the Dickens error, and try five exercises.

## Try it in a minute

Open [the interactive report](docs/demo.html) in a browser after downloading the repository. Select **unknown2** to investigate the one wrong prediction. The report contains aggregate counts and rates, so you can explore all four results without the original novels.

To run the full pipeline on a tiny fictional example, open a terminal at the repository root.

```powershell
python inkmatch.py --sample examples/mystery.txt --refs examples/references --html result.html
```

Open the newly created `result.html`. The group travel log should rank ahead of the diary. This example demonstrates the interface. The passages are much too short for reliable attribution.

## The book challenge

Each author has one reference novel and one different novel to identify. The program ranked the correct author first for **3 of 4** samples. Four comparisons are too few to estimate general accuracy.

| Sample | Test novel | Closest reference | Distance | Result |
|---|---|---|---:|---|
| unknown1 | The Sign of the Four | Doyle · A Study in Scarlet | 90.35 | Correct |
| unknown2 | A Tale of Two Cities | Doyle · A Study in Scarlet | 80.21 | Missed Dickens |
| unknown3 | Emma | Austen · Pride and Prejudice | 81.84 | Correct |
| unknown4 | Adventures of Huckleberry Finn | Twain · The Adventures of Tom Sawyer | 155.89 | Correct |

### Why Dickens looked like Doyle

The strongest clue was a single letter. **“I”** appeared 14.24 times per thousand words in *A Tale of Two Cities*, 20.16 in Doyle’s reference and 34.82 in Dickens’s *Great Expectations*. That word alone gave Doyle a 14.66-point advantage. **“The”** added another 14.21 points. Together they explain about 72% of the net 40.01-point lead, using unrounded rates.

This suggests a possible confounder. A first-person narrator like Pip can influence the profile as much as the author. A follow-up experiment could compare several books per author, group them by narrative perspective, and reserve fresh novels for testing.

## Reproduce the results

If you have the second edition companion ZIP, leave it compressed. The command below assumes it sits one directory above this repository.

```powershell
python inkmatch.py --book ../additional_book_files.zip --html challenge.html
```

The loader reads the chapter 11 files directly, skipping the first 1,000 whitespace-separated items of every book to reduce front matter. This heuristic can also remove opening prose. The answer key comes from the title pages and is attached after scoring.

For your own English texts, put two or more UTF-8 files in a reference directory. Each filename supplies a label. Keep the mystery text separate. Use comparable lengths and remove headers consistently. Custom files are processed in full.

```powershell
python inkmatch.py --sample mystery.txt --refs references --json > scores.json
```

Reports include filenames without extensions and word statistics. Review them before sharing. Choose a fresh output filename for each HTML report.

## How scoring works

1. Normalize case and curly apostrophes. Count words, keeping contractions together.
2. For each tracked word, divide its count by the total word count and multiply by 1,000.
3. Sum the absolute differences between the sample and each reference across all 104 rates. This is Manhattan distance. Smaller values rank higher. Exact ties sort alphabetically.
4. For each word, subtract the winner’s absolute difference from the runner-up’s. The report shows the six largest positive contributions to the winner’s lead.

The tool always ranks the available candidates, even if the true author is absent. Distances are descriptive scores. They carry no probability or proof of authorship.

## Development and verification

```powershell
python -m doctest inkmatch.py
python -m unittest discover -s tests -v
```

GitHub Actions runs both commands on Python 3.11 through 3.14. The tests use synthetic inputs, including a ZIP with deliberately misleading labels to check that predictions depend on text alone.

| File | What to inspect |
|---|---|
| [inkmatch.py](inkmatch.py) | Tokenization, frequency profiles, distance calculation, ZIP reader and CLI |
| [report.html](report.html) | Offline report template and word-level explanations |
| [tests/test_inkmatch.py](tests/test_inkmatch.py) | Edge cases, invariants and end-to-end checks |

## Project background

An AI-assisted capstone inspired by chapter 11 of *Learn AI-Assisted Python Programming*, second edition, by Leo Porter and Daniel Zingaro (Manning). ChatGPT assisted with implementation, tests and documentation. The comparison uses explicit rules and runs without an AI service. The book, publisher code and companion texts are excluded.
