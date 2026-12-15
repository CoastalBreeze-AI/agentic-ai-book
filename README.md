# Agentic AI: Foundations, Architectures, and Systems — Code

The code for *Agentic AI: Foundations, Architectures, and Systems*, by Kevin A. Lee, PhD, Book 4 of the Computer Science Series. The book builds one agent, from a basic loop to a tested, secured multi-agent system, with a thin, provider-neutral model interface.

This repository matches the **first printing, 2026**. Corrections are listed in [ERRATA.md](ERRATA.md).

## What's here

| Item | Contents |
|---|---|
| `lib/agent.py` | The agent of Chapter 5, assembled as Appendix A, Section A.3 says: Listings 5.1 to 5.4, Listing 5.6, and the `use` and `say` helpers from Listing 9.1 |
| `lib/chNN.py` | Each chapter's listings, from Chapter 6 to 16, in library form: the definitions, with the printed demonstrations removed |
| `lib/notes_server.py` | Listing 8.1, the small MCP server that Chapter 8's listings start as a separate process |
| `demos/chNN_demo.py` | The demonstrations that `lib/` leaves out, one runnable script per chapter, from Chapter 1 to 16. Each prints the output shown in the book |
| `diagrams/` | The book's 10 diagrams as SVG files, one per figure (`chNN/figNN_MM.svg` is Figure N.M). They're part of the book, not the code: see License below |
| `CHECKSUMS.txt` | The SHA-256 hash of every file in `lib/` |
| `ERRATA.md` | Corrections to the book and the code |

Every file in `lib/` was generated from the book's listings, so it matches the printed code. The scripts in `demos/` were generated the same way. There are no solutions to the lab tasks and no tests here: in the book's labs, you extend your own copy of the agent, and the automated tests for them belong to the graded labs.

**Download it and use it.** You don't need to type `agent.py` or the chapters' listings (Appendix A, Section A.3). The labs teach by having you run the agent, test it, break it, and extend it. Typing is optional: Chapter 5's first lab task suggests typing the agent loop, `run_agent`. Keep an untouched copy, so that you can go back to it after you change a file.

## Quick start

**Python 3.12 or newer is recommended** (the listings were tested on 3.12 and 3.14; Chapter 5's lab states 3.10 as the minimum). The code uses only Python's standard library. NumPy is needed only for Listing 4.1.

No Git? On this page, choose **Code**, then **Download ZIP**, and unzip it. Otherwise, clone the repository:

```text
git clone https://github.com/coastalbreeze-ai/agentic-ai-book.git
cd agentic-ai-book
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install numpy        # only for Listing 4.1
```

On Windows, also set `$env:PYTHONUTF8 = "1"` (Appendix A, Section A.2).

The modules import each other by plain name (`from agent import *`), and Chapter 8 starts `notes_server.py` from the current folder, so work in `lib/`, or put your own scripts there:

```text
cd lib
python -c "import agent, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13, ch14, ch15, ch16; print('lib imports')"
```

**Run a chapter's demonstrations** from the repository's top folder (from `lib/`, run `cd ..` first):

```text
python demos/ch05_demo.py
```

They use scripted models and simulations, so they need no network or API key, and each takes a few seconds at most. Only Chapter 4's needs NumPy. They import `lib/`, so if you change a file there, the demonstrations run your version. Listing 12.4, a Docker command, isn't included.

To use `lib` from another folder, set `PYTHONPATH` to it, for example `export PYTHONPATH=$PWD/lib` (Windows PowerShell: `$env:PYTHONPATH = "$PWD\lib"`), and copy `notes_server.py` next to your Chapter 8 scripts.

The scripted model, `ScriptedModel`, needs no network or API key. To use a local or hosted model, see Appendix A, Sections A.4 and A.5.

## Safety

Read Appendix A, Section A.6, before running anything with a real model. In short: never run model-written code outside a sandbox with no credentials and no network, give agents only a disposable folder, use fake data and fake secrets, attack only what you own, and set limits on steps, tokens, and spending.

To check that your copy of `lib` is unchanged, run `sha256sum -c CHECKSUMS.txt` (macOS: `shasum -a 256 -c CHECKSUMS.txt`). The repository's `.gitattributes` stops Git from converting line endings, which would change the hashes.

## What's not here

The solutions manual, the graded labs and their starter code, reference solutions, and tests, exam materials, slides, and other instructor materials are not in this repository. Instructors can request them by email at [instructors@coastalbreeze.ai](mailto:instructors@coastalbreeze.ai).

## License

The code in this repository is released under the [MIT License](LICENSE), copyright 2026 Kevin A. Lee. The book's text is not covered by that license; it remains under the book's copyright, all rights reserved. The diagrams in `diagrams/` are part of the book too: they are copyright 2026 Kevin A. Lee, all rights reserved, and not covered by the MIT License.
