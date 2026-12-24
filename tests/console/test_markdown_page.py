"""The contributing page builds without `myst-parser` as well."""

from __future__ import annotations

import importlib.util
import pathlib
import typing

import pytest
from sphinx.application import Sphinx

EXTENSIONS: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[2] / 'docs' / '_ext'
)


@pytest.mark.no_freezegun
@pytest.mark.parametrize(
    ('text', 'title'),
    [
        ('intro\n\n# Spam & eggs\n\n*ham*\n', 'Spam &amp; eggs'),
        ('ham', 'page'),
    ],
)
def test_page_is_shown_as_text_without_myst_parser(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    text: str,
    title: str,
) -> None:
    """The file ends up in a literal block under its first heading.

    Args:
        tmp_path: Directory for a documentation project of one page.
        monkeypatch: Hides `myst-parser` and makes the extension
            importable.
        text: The Markdown file.
        title: The start of the heading that the page gets.
    """
    find_spec: typing.Any = importlib.util.find_spec

    def without_myst(name: str, *args: typing.Any) -> typing.Any:
        """Find every module except `myst_parser`.

        Args:
            name: The module to find.
            *args: Passed on to `importlib.util.find_spec`.

        Returns:
            The module spec, or `None` for `myst_parser`.
        """
        return None if name == 'myst_parser' else find_spec(name, *args)

    monkeypatch.setattr(importlib.util, 'find_spec', without_myst)
    monkeypatch.syspath_prepend(str(EXTENSIONS))
    source: pathlib.Path = tmp_path / 'docs'
    source.mkdir()
    (tmp_path / 'page.md').write_text(text)
    (source / 'conf.py').write_text(
        "extensions = ['markdown_page']\nhighlight_language = 'none'\n"
    )
    (source / 'index.rst').write_text('.. markdown-page:: ../page.md\n')

    app: Sphinx = Sphinx(
        source,
        source,
        tmp_path / 'html',
        tmp_path / 'doctrees',
        'html',
        status=None,
        warningiserror=True,
    )
    app.build()

    html: str = (tmp_path / 'html' / 'index.html').read_text()
    assert f'<h1>{title}' in html
    assert '<pre>' in html
    assert text.splitlines()[-1] in html
