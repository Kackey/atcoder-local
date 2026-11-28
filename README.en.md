# atcoder-local

[![test](https://github.com/Kackey/atcoder-local/actions/workflows/test.yml/badge.svg)](https://github.com/Kackey/atcoder-local/actions/workflows/test.yml)

[日本語](README.md) | English

An **unofficial** tool for solving AtCoder problems in your local VS Code instead of the browser.
Import sample cases from a problem page with a bookmarklet, then run the tests for that problem with a single shortcut (inspired by online-judge-tools).
This is the AtCoder version of [paiza-local](https://github.com/Kackey/paiza-local).

## Features

- Bookmarklet: copies the sample cases and time limit of the open problem page to the clipboard (nothing is sent to any server). On the print page, it copies every problem in the contest at once
- `import`: creates a problem folder (`main.py` and `test/`) from the clipboard. `main.py` is a copy of `templates/main.py` (empty by default)
- `test`: runs `main.py` against every case in the folder's `test/` and shows AC / WA / RE / TLE (with a diff on WA). The time limit comes from the problem page
- Test only the problem you have open, from a VS Code task
- Step through `main.py` in the VS Code debugger with a test case you pick (the verdict is shown at the end)

## Setup

Requirements: Python 3.9 or later (check with `python3 --version`). No extra libraries or installation needed.

```sh
git clone https://github.com/Kackey/atcoder-local.git
```

Open the folder in VS Code and the tasks are ready to use.

### Register the bookmarklet (first time only)

1. In VS Code, open the Command Palette (`⌘ + Shift + P`) → "Tasks: Run Task" → "atcoder: bookmarklet"
2. Copy the line starting with `javascript:` shown in the terminal
3. Create a new bookmark in your browser, name it (e.g. "atcoder-local"), paste the line from step 2 as the URL, and save

## Usage

1. Open an AtCoder problem page in your browser and click the "atcoder-local" bookmark (the sample cases are copied to the clipboard)
   - A single problem: run it on the problem page (e.g. `https://atcoder.jp/contests/abc300/tasks/abc300_a`)
   - Every problem in a contest: run it on the print page (e.g. `https://atcoder.jp/contests/abc300/tasks_print`)
2. In VS Code, run "Tasks: Run Task" → "atcoder: import" to create the problem folders under `problems/`
3. Write your solution in the generated `main.py`
4. With `main.py` open, run "Tasks: Run Test Task" to test that problem. Assign a shortcut to run it with one key (see the [Appendix](#appendix-optional))

Problem folder layout (test cases use the same format as [online-judge-tools](https://github.com/online-judge-tools/oj)):

```
problems/
└── abc300/
    ├── a/
    │   ├── main.py
    │   ├── problem.json
    │   └── test/
    │       ├── sample-1.in
    │       ├── sample-1.out
    │       └── ...
    ├── b/
    └── ...
```

If you import the same problem again, only the test cases are updated; `main.py` is never overwritten.

To use it from the terminal, run `pip install -e tool` to get the `atc test` / `atc import` / `atc bookmarklet` commands (not needed for the VS Code tasks).

## Debugging

You can step through `main.py` in the VS Code debugger, using one test case of your choice as input.

Required extensions (VS Code recommends them when you open this folder):
- [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) / [Python Debugger](https://marketplace.visualstudio.com/items?itemName=ms-python.debugpy)
- [Command Variable](https://marketplace.visualstudio.com/items?itemName=rioj7.command-variable) (shows the list to pick a test case from)

Steps:
1. Open `main.py` and set breakpoints where you want to stop
2. In "Run and Debug", choose "atcoder: debug" and press F5
3. A list of the `.in` files in `test/` appears at the top of the window; pick one
4. `main.py` runs with that case as standard input and stops at your breakpoints. When it finishes, the verdict against the `.out` file (AC / WA, etc.) is shown in the terminal

- Works whether you read input with `input()`, `sys.stdin`, or `open(0)`
- No time limit is applied while debugging
- It can't be started while a file other than `main.py` (such as an `.in` file) is open

## Appendix (optional)

### Keyboard shortcuts

Assigning shortcuts to "atcoder: import" and "Tasks: Run Test Task" lets you import and test with a single key each. The sample below uses `Shift + Cmd + I` to import and `Shift + Cmd + T` to test (macOS).

1. In the Command Palette (`⌘ + Shift + P`), choose "Preferences: Open Keyboard Shortcuts (JSON)" to open `keybindings.json`
2. Paste the two entries below inside the outermost `[ ]` and save (if there are existing entries, put a `,` between the neighboring `}` and `{`)

```json
{
  "key": "shift+cmd+i",
  "command": "workbench.action.tasks.runTask",
  "args": "atcoder: import"
},
{
  "key": "shift+cmd+t",
  "command": "workbench.action.tasks.test"
}
```

If the file is empty, make the whole file look like this:

```json
[
  {
    "key": "shift+cmd+i",
    "command": "workbench.action.tasks.runTask",
    "args": "atcoder: import"
  },
  {
    "key": "shift+cmd+t",
    "command": "workbench.action.tasks.test"
  }
]
```

Notes:

- These are user-level settings that apply to all of VS Code. `Shift + Cmd + T` normally reopens the last closed editor; this assignment overrides it. Pick another key if that bothers you
- "Tasks: Run Test Task" tests the problem in the folder of the file you have open, so run it with `main.py` open

### Keeping your solutions on GitHub

`problems/` (problems and your solutions) is listed in `.gitignore` so it is never published, which means you cannot commit solutions in this repository as is. If you want to keep your solutions on GitHub, create a **private repository** copied from this one and register this repository as `upstream`. You can then pull tool updates from `upstream`.

GitHub's "Fork" does not work for this: a fork of a public repository is always public.

#### Preparation (first time only)

1. Create an empty private repository on GitHub (e.g. `atcoder-practice`; do not add a README, .gitignore, or license)
2. Clone this repository under the new name and switch the remotes

   ```sh
   git clone https://github.com/Kackey/atcoder-local.git atcoder-practice
   cd atcoder-practice
   git remote rename origin upstream
   git remote set-url --push upstream no_push
   git remote add origin git@github.com:<your-username>/atcoder-practice.git
   ```

   `git remote set-url --push upstream no_push` prevents you from accidentally pushing your solutions to this public repository (pulling from `upstream` still works).

3. Remove the `problems/` line from `.gitignore`
4. Rewrite the publishing/commit rules in `CLAUDE.md` for a private repository (e.g. "commit problems/ as a record of solutions"). Otherwise Claude will avoid committing `problems/`
5. Commit and run `git push -u origin main`

#### Pulling tool updates

```sh
git pull upstream main
git push origin main
```

Make tool improvements in this repository and only touch `problems/` in the private one; that way merges almost never conflict. If the `.gitignore` or `CLAUDE.md` you edited in steps 3 and 4 conflicts, keep the private repository's version.

## Built with Claude

This repository is designed and built in collaboration with Claude, as part of #KackeyAI.

- `CLAUDE.md`: usage and rules that Claude reads first when working on the repository
- `docs/spec.md` / `docs/tool-spec.md`: specifications (Japanese)
- `tool/CLAUDE.md`: rules loaded only when working on the tool itself

## Disclaimer

- This tool is not affiliated with AtCoder.
- Check AtCoder's terms and contest rules, and use it at your own risk.
- This tool never accesses AtCoder's servers on its own. Sample cases are imported from pages you open yourself in the browser.
- For problems that accept floating-point error or multiple correct answers, correct output may still be shown as WA.
- `problems/` (sample cases and your solutions) is listed in `.gitignore` so it is not published. To keep your solutions, see [Keeping your solutions on GitHub](#keeping-your-solutions-on-github).

## License

[MIT License](LICENSE)
