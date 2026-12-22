"""Compare English writing samples using the frequencies of common words."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import BadZipFile, ZipFile

WORDS = """
a an the and or but if as than for of at to in by with from on into about
over up out down through after before between under without that this these those
who what which when where why how i me my we us our you your he him his she her
it its they them their am is are was were be been being have has had do did does
would could should can will may might must shall not no so very there then now
only more some any all such much too even also never again still yet here
""".split()
TOKEN = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
AUTHORS = {
    "Arthur Conan Doyle": "Arthur_Conan_Doyle",
    "Charles Dickens": "charles_dickens",
    "Jane Austen": "jane_austen",
    "Mark Twain": "mark_twain",
}


def profile(text):
    """Return word count and feature rates per thousand words.

    >>> profile("The cat and the dog.")[1]["the"]
    400.0
    """
    tokens = Counter(TOKEN.findall(text.casefold().replace("’", "'")))
    size = tokens.total()
    if not size or not any(tokens[w] for w in WORDS):
        raise ValueError("Sample needs recognizable English function words.")
    return size, {w: 1000 * tokens[w] / size for w in WORDS}


def compare(label, text, references):
    """Rank all references and retain additive evidence for each distance."""
    if len(references) < 2:
        raise ValueError("Supply at least two reference texts.")
    size, rates = profile(text)
    ranking = []
    for author, (length, ref) in references.items():
        gaps = {w: abs(rates[w] - ref[w]) for w in WORDS}
        ranking.append(dict(author=author, words=length, distance=sum(gaps.values()),
                            rates=ref))
    ranking.sort(key=lambda row: (row["distance"], row["author"]))
    return dict(sample=label, words=size, rates=rates, ranking=ranking)


def benchmark(path):
    """Read the companion archive in place. Keep answer labels out of scoring."""
    with ZipFile(path) as archive:
        def read(name):
            data = archive.read(f"additional_book_files/ch11/{name}.txt")
            # Skip the opening 1,000 whitespace-delimited items to reduce front matter.
            return " ".join(data.decode("utf-8-sig").split()[1000:])

        refs = {name: profile(read("known_authors/" + stem))
                for name, stem in AUTHORS.items()}
        results = []
        for index, answer in enumerate(AUTHORS, 1):
            name = f"unknown{index}"
            result = compare(name, read(name), refs)
            result["expected"] = answer
            results.append(result)
    return results


def render(results):
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    # A filename can contain markup. Keep it inside the script's JSON data.
    payload = json.dumps(results, ensure_ascii=True).replace("<", r"\u003c")
    return template.replace("__DATA__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--book", type=Path, help="Path to additional_book_files.zip")
    source.add_argument("--sample", type=Path, help="UTF-8 text to compare")
    parser.add_argument("--refs", type=Path, help="Directory of named .txt references")
    parser.add_argument("--html", type=Path, help="Create a new offline report")
    parser.add_argument("--json", action="store_true", help="Print raw results")
    args = parser.parse_args()
    if bool(args.sample) != bool(args.refs):
        parser.error("Use --sample and --refs together.")
    try:
        if args.book:
            results = benchmark(args.book)
        else:
            refs = {}
            for path in sorted(args.refs.glob("*.txt")):
                if path.samefile(args.sample):
                    parser.error("Move the sample outside the reference set.")
                refs[path.stem] = profile(path.read_text(encoding="utf-8-sig"))
            results = [compare(args.sample.stem, args.sample.read_text(encoding="utf-8-sig"), refs)]
        if args.html:
            page = render(results)
            with args.html.open("x", encoding="utf-8") as output:
                output.write(page)
    except (ValueError, KeyError, BadZipFile, OSError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for result in results:
            print(result["sample"], f'({result["words"]:,} words)')
            for row in result["ranking"]:
                print(f'  {row["distance"]:7.2f}  {row["author"]}')


if __name__ == "__main__":
    main()
