"""Start the study with `python -m lol_win`.

What it does: hands control to the study, so there is only one way to run it.
Who calls it: tasks.py, for the tasks `up` and `demo`.
What it returns: nothing; the study prints its findings and writes two files in docs/.

    python -m lol_win -> study.main() -> docs/results.json + docs/weights.json
"""

# All the work lives in study.py, where tests can call it without a new process.
from lol_win.study import main

# Runs only as a program, so a tool that imports every module starts nothing.
if __name__ == "__main__":
    # The study takes well under a minute on a laptop.
    main()
