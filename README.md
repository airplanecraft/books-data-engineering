# Data Engineering for AI, Step by Step

[Companion repository](https://github.com/airplanecraft/books-data-engineering) · English edition · Python 3.12 and DuckDB 2.0.1

Extract the code ZIP into a new folder. Run the commands from the directory containing this file. All names, transactions and records are fictional. Use the supplied files only. No API keys or cloud accounts are needed.

## Follow one order

Chapters 1–3 use the Python standard library. In Windows Command Prompt replace `python3.12` with `py -3.12`.

```sh
python3.12 ch01/run.py
python3.12 ch01/check.py
python3.12 ch02/run.py --from ch01/out
python3.12 ch02/check.py
python3.12 ch03/run.py --from ch02/out
python3.12 ch03/check.py
```

On the unchanged TR-104 order you can confirm 60 USD, with 40 USD still unconfirmed. Check that the two parts become 6000 and 4000 cents. Compare the people identified by sales and claims under the same local number 17.

## Install the database package

On macOS or Linux, open a terminal at the code root.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
```

In Windows Command Prompt use these two lines instead.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
```

In that same terminal, install the pinned dependency. Allow network access for this step. Once the package is installed the data exercises run locally.

```sh
python -m pip install -r requirements.txt
python -c "import duckdb; print(duckdb.__version__)"
python ch04/run.py --from ch03/out
python ch04/check.py
```

Look for version 2.0.1. In a new terminal, return to this directory and repeat the activation line for your system before using `python`.

## Check the examples

Use each chapter's README for its starting files, listing numbers and commands. Omit `--from` to use the supplied starting files for a chapter that accepts the option. To carry an experiment forward, pass the actual output directories in the order shown in the chapter. Work files may keep edits across runs. Extract a separate copy for a clean start.

```sh
python -m unittest discover -s tests -v
```

Try the exercises before opening the corresponding directory under `solutions`. The [MIT License](LICENSE) covers the code. Book text and artwork are excluded.
