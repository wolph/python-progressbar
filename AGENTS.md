<!-- ppt-begin: agents -->
# Agent instructions

You are an AI agent working on progressbar2.
These rules apply to the code you write or change. Leave existing code that
doesn't follow them alone, because bringing it in line is separate work and
would bury your change in the diff.

[CONTRIBUTING.md](CONTRIBUTING.md) has the commands, under "Setting up" and
"Running the tests".

## Before you report it as done

- Run the tests and the checks and read their output, because a change that
  was never run is a guess.
- Cover every line and branch you add with a test, because code without a test
  breaks without anyone noticing.
- Never change or delete an existing test to make it pass. Those tests record
  behaviour that users rely on, so when one fails, fix your change.

## Compatibility

- Keep the public API working, because other people's code depends on it. A
  name that has to go gets a deprecation warning first.
- Write code that runs on every Python version that `requires-python` in
  `pyproject.toml` allows, so check the oldest one before you use a newer
  feature.
- Ask before you add a dependency, because everyone who installs
  progressbar2 gets it as well.

## Code

- Keep lines within 79 characters, use single quotes for strings and use
  f-strings for formatting. Ruff enforces the line length and the quotes, and
  "Automatic formatting" in CONTRIBUTING.md has the command that fixes them.
- Annotate every function signature and every variable, as in
  `count: int = 0`, so a reader never has to work out a type.
- Give every function and class a docstring in Google style, tests included,
  so a reader knows what it is for before reading the body.
- Show how a public function is used with a doctest in its docstring, because
  an example is the first thing a reader looks for.
- Keep functions short. When one does two things, split it, because a short
  function can be named, tested and reused on its own.
- Import modules and reach names through them: `import pathlib` with
  `pathlib.Path`, or `from package import module`. That way every name shows
  where it comes from. Only an `__init__.py` imports names directly, to
  re-export the public API.
- In Django code, give a module an alias when apps share its name, as in
  `from app import models as app_models`.
- Write a test as a plain pytest function instead of a method on a class,
  because fixtures and parametrisation already share the setup.

## Commits and pull requests

- Branch from `develop` and open the pull request against `develop`, because
  that is where the next release is put together.
- Start the commit subject with the kind of change (`fix:`, `feat:`, `docs:`,
  `test:`, `perf:`, `refactor:`, `build:`, `ci:`, `chore:` or `style:`),
  followed by a summary in lower case. Say in the body why the change was
  needed, because the diff already shows what changed.
- Keep a pull request to one change, because a small one is reviewed sooner.
- Open a pull request, an issue or a comment only when the person you work for
  asked you to. Otherwise hand your work to them, because they are the one who
  answers for it. [AI_POLICY.md](AI_POLICY.md) has the rest.

## Writing

- Write documentation, docstrings and comments in British spelling by default,
  such as "behaviour" and "initialise". Identifiers and API names keep the
  spelling they have.
- Use plain ASCII punctuation, so straight quotes and a plain hyphen, because
  they look the same in every terminal and editor.
- Leave out emoji and sales language such as "seamless" or "powerful". Say
  what the code does and where it stops working.
<!-- ppt-end: agents -->

## python-progressbar

- Every test runs with the clock frozen by freezegun and with `time.sleep`
  replaced by a jump of that clock (`tests/conftest.py`), so a test never
  waits and never measures real time. A test that needs a real clock carries
  `@pytest.mark.no_freezegun`.
- `tests/test_api_surface.py` compares the public names and their signatures
  with `tests/api_surface_snapshot.json`, so a removed name or a changed
  parameter fails it. Regenerate the file by running that test with
  `PROGRESSBAR_UPDATE_API_SNAPSHOT=1` set, and only after a reviewed addition,
  because the snapshot records what users can call.
- `uv run pytest` doesn't measure coverage, because the coverage options are
  in the `[testenv]` command of `tox.ini`. The 100% gate only runs in the tox
  environments and in CI, so that is where a missing test shows up.

<claude-mem-context>
# Memory Context

# [python-progressbar] recent context, 2026-05-11 12:05am GMT+2

Legend: 🎯session 🔴bugfix 🟣feature 🔄refactor ✅change 🔵discovery ⚖️decision 🚨security_alert 🔐security_note
Format: ID TIME TYPE TITLE
Fetch details: get_observations([IDs]) | Search: mem-search skill

Stats: 1 obs (414t read) | 19,980t work | 98% savings

### May 11, 2026
2388 12:04a ✅ CI/tox config updated to test Python 3.10–3.15

Access 20k tokens of past work via get_observations([IDs]) or mem-search skill.
</claude-mem-context>
