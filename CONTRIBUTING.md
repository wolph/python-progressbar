# Contributing

Contributions are welcome: bug reports, fixes, features, and
documentation.

<!-- ppt-begin: reporting -->
## Reporting bugs

Search the [existing issues](https://github.com/wolph/python-progressbar/issues) first, then open
a [new issue](https://github.com/wolph/python-progressbar/issues/new/choose) with the bug report
form. It asks for a reproduction, the real output and your versions, because
those are needed to find the cause.

Report a vulnerability privately instead, as described in
[SECURITY.md](https://github.com/wolph/python-progressbar/blob/develop/SECURITY.md).
<!-- ppt-end: reporting -->

## Types of Contributions

### Fix Bugs

Look through the GitHub issues for bugs. Anything tagged with "bug"
is open to whoever wants to implement it.

### Implement Features

Look through the GitHub issues for features. Anything tagged with "feature"
is open to whoever wants to implement it.

### Write Documentation

The documentation lives in `docs/` and is built with Sphinx. The
sections below cover the parts of that build that are easy to get wrong.

### Regenerating the API reference

The `docs/progressbar*.rst` pages are generated once with `sphinx-apidoc` and then
committed and hand-maintained, not regenerated on every build. Never pass `-f`/`--force`
when running it again: that silently discards hand-added options, such as
`docs/progressbar.bar.rst`'s `:member-order: bysource`. If you add a new module under
`progressbar/`, generate its page the same way the rest were generated and link it into
`docs/progressbar.rst`'s `Submodules` toctree yourself:

```console
uv run sphinx-apidoc -e -o docs/ progressbar '*/os_specific/*' '*/six.py'
```

The docs build runs with `-W` (warnings fail the build), so a page that exists but isn't
linked into a toctree fails immediately with "document isn't included in any toctree".
You'll know right away if you forgot this step.

### Regenerating demo animations

`python scripts/render_demos.py` captures each example attached to a pty, so
it requires a POSIX system. The generated SVGs are committed, and CI regenerates
and diffs them on Linux, so Windows contributors do not need to run it.

Two demos -- `howto/multibar` and `readme/multibar` -- are excluded from
that diff (`Demo.drift_check = False` in `docs/examples/_registry.py`):
`MultiBar` renders from a background thread that races the main thread's
updates, so how many redraws land before both bars finish is a real OS
thread-scheduling outcome, not something this script can pin down. `--check`
prints exactly which demos it skipped and why on every run rather than
silently passing over them. If you change either demo, regenerate its SVG
(`python scripts/render_demos.py --only readme/multibar`, for instance) and
hand-verify the result instead of relying on `--check`.

### Adding an example

1. Write `docs/examples/<section>/<name>.py` with a module docstring, a
   `main()` function, and no terminal-forcing arguments.
2. Register it in `docs/examples/_registry.py`.
3. Run `python scripts/render_demos.py --only <section>/<name>`.
4. Reference it from a page with `.. demo:: <section>/<name>`.

`tests/test_docs_examples.py` fails if an example exists without a registry
entry or vice versa, and `tox -e docs-demos` fails if a committed animation is
stale.

### Submit Feedback

The best way to send feedback is to file an issue at <https://github.com/WoLpH/python-progressbar/issues>.

If you are proposing a feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.

## Setting up

Ready to contribute? Here's how to set up `python-progressbar` for local development.

1. Fork the `python-progressbar` repo on GitHub.
2. Clone your fork locally:

   ```console
   git clone --branch develop git@github.com:your_name_here/python-progressbar.git
   ```

3. Install your local copy into a virtualenv. Assuming you have `uv` installed, this is how you set up your fork for local development:

   ```console
   cd python-progressbar
   uv sync --python 3.14
   ```

   Without `--python 3.14`, uv can pick Python 3.15, and that doesn't work
   yet: with the versions in `uv.lock`, `python-utils` fails on import there.

4. Create a branch for local development with [git-flow-avh](https://github.com/petervanderdoes/gitflow):

   ```console
   git-flow feature start name-of-your-bugfix-or-feature
   ```

   Or without git-flow:

   ```console
   git checkout -b feature/name-of-your-bugfix-or-feature
   ```

   Now you can make your changes locally.

## Running the tests

Before committing, format the changed Python files, then check the
whole tree and run the tests, including other Python versions with tox:

```console
uvx ruff@latest format path/to/changed.py
uvx ruff@latest check .
uvx ruff@latest format --check .
uv run pytest
uvx tox
```

tox skips a Python version that isn't installed. Python 3.15 is experimental,
so CI doesn't fail on the `py315` environment, and at the time of writing
(December 2026) `tests/test_api_surface.py` fails there.

Stage the formatted changes before committing. A checkout-local
pre-commit gate, when installed, checks the staged snapshot with current
Ruff and the configured pre-commit hooks, including the CI-pinned Ruff
version. It leaves partially staged files untouched. Configured fixes
run only in the disposable snapshot and cause the commit to be rejected.

To run a subset of tests:

```console
uv run pytest tests/some_test.py
```

The pull request should work for every supported Python version (see
`requires-python` in `pyproject.toml`). CI runs the full matrix on
GitHub Actions for every pull request.

Commit your changes and push your branch to GitHub with [git-flow-avh](https://github.com/petervanderdoes/gitflow):

```console
git add .
git commit -m "Your detailed description of your changes."
git-flow feature publish
```

Or without git-flow:

```console
git add .
git commit -m "Your detailed description of your changes."
git push -u origin feature/name-of-your-bugfix-or-feature
```

Submit a pull request through the GitHub website.

<!-- ppt-begin: formatting -->
## Automatic formatting

You don't have to spend time on formatting. On a pull request the autofix.ci
app applies the fixes Ruff can make and commits them to your branch, also when
you work from a fork. What Ruff can't fix still fails the lint check and needs
your attention.

Apply the same fixes locally with:

```console
uvx --with tox-uv tox -e ruff-fix
```
<!-- ppt-end: formatting -->

<!-- ppt-begin: ai-use -->
## AI use

You can use AI tools, as long as you have read and understood every change you
submit and answer review questions yourself. Say in one sentence which tool you
used, what it did and what you checked. Pull requests and issues that an agent
submits on its own aren't accepted.

The full text is in
[AI_POLICY.md](https://github.com/wolph/python-progressbar/blob/develop/AI_POLICY.md).
<!-- ppt-end: ai-use -->

<!-- ppt-begin: pull-requests -->
## Pull requests

1. Create your branch from `develop` and open the pull request against
   `develop`.
2. Keep it to one change. For a new feature or a change in behaviour, open an
   issue first so the design can be discussed before you write the code.
3. Add tests, and update the documentation if the behaviour changes. A bug fix
   comes with a test that fails without the fix.
4. Run the tests locally and list the commands in the pull request.

If a question about your pull request stays open for 14 days, it closes
automatically. Leave a comment when you have time to continue, and it can be
reopened.
<!-- ppt-end: pull-requests -->
