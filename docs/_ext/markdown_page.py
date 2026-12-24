"""Include a Markdown file as a page, with or without `myst-parser`.

`myst-parser` renders the file like the rest of the documentation. It is
optional: without it the file is shown as it was written, in a literal
block under its first heading. The documentation therefore still builds
with the requirements that were enough for 4.7.1, and `myst-parser`
stays out of the `docs` extra.
"""

from __future__ import annotations

import importlib.util
import pathlib
import typing

from docutils import nodes
from sphinx.directives import other

if typing.TYPE_CHECKING:
    from sphinx.application import Sphinx

#: The parser that the `include` directive hands the file to.
PARSER: str = 'myst_parser.sphinx_'


def have_myst_parser() -> bool:
    """Return whether `myst-parser` is installed.

    Returns:
        `True` when the `myst_parser` package can be imported.
    """
    return importlib.util.find_spec('myst_parser') is not None


def first_heading(path: pathlib.Path) -> str:
    """Return the text of the first Markdown heading in `path`.

    Args:
        path: The Markdown file.

    Returns:
        The heading without its `#` marks, or the name of the file when
        it has no heading.
    """
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('#'):
            return line.lstrip('#').strip()

    return path.name


class MarkdownPage(other.Include):
    """Include a Markdown file, rendered when `myst-parser` is there.

    Use it as `.. markdown-page:: ../CONTRIBUTING.md`, with the path
    relative to the document, as for `include`.
    """

    def run(self) -> list[nodes.Node]:
        """Include the file through `myst-parser` or as a literal block.

        Returns:
            The nodes of the rendered file, or one section that holds
            the first heading as its title and the file as a literal
            block.
        """
        if have_myst_parser():
            # The option holds the parser class up to docutils 0.21 and
            # its name from 0.22 on, so the directive's own conversion
            # function decides which of the two it gets
            self.options['parser'] = self.option_spec['parser'](PARSER)
            return super().run()

        _, filename = self.env.relfn2path(self.arguments[0])
        title: str = first_heading(pathlib.Path(filename))
        self.options['literal'] = None
        section: nodes.section = nodes.section()
        section['names'].append(nodes.fully_normalize_name(title))
        section += nodes.title(title, title)
        section += super().run()
        self.state.document.note_implicit_target(section, section)
        return [section]


def setup(app: Sphinx) -> dict[str, bool]:
    """Register the directive, and `myst-parser` when it is installed.

    Args:
        app: The Sphinx application.

    Returns:
        The extension metadata: safe for parallel reading and writing.
    """
    if have_myst_parser():
        app.setup_extension('myst_parser')

    app.add_directive('markdown-page', MarkdownPage)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
