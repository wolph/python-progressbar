"""Workload for `ppt check-perf`: timed cases for every public name.

Every case is written from the last release, so that it runs unchanged
on the release and on the working tree. A key is the public name it
measures, with a label in square brackets for a second input. The set-up
runs once, when the module is loaded, and is not timed.
"""

from __future__ import annotations

import atexit
import collections.abc
import datetime
import importlib
import io
import pathlib
import shutil
import sys
import tempfile
import types
import typing
import warnings

import progressbar
import progressbar.__main__
from progressbar import widgets
from progressbar.terminal import colors

# set-up at module level, outside the lambdas, is not timed

#: The everyday bar counts to one hundred, as the ProgressBar docstring does.
MAX_VALUE: int = 100
HALFWAY: int = MAX_VALUE // 2
ITEMS: range = range(MAX_VALUE)
#: The values of `update(i + 1)` in a loop over the items.
STEPS: range = range(1, MAX_VALUE + 1)
#: A forced update draws a line every time, so those cases take ten steps.
FORCED_STEPS: range = range(10, MAX_VALUE + 1, 10)


def _bar(
    max_value: int | None = MAX_VALUE, **kwargs: typing.Any
) -> progressbar.ProgressBar:
    """Return a fresh bar that writes to its own in-memory stream."""
    return progressbar.ProgressBar(
        max_value=max_value, fd=io.StringIO(), **kwargs
    )


def _null_bar() -> progressbar.NullBar:
    """Return a fresh bar that draws nothing."""
    return progressbar.NullBar(max_value=MAX_VALUE, fd=io.StringIO())


def _run(
    bar: progressbar.ProgressBar,
    values: collections.abc.Iterable[int] = STEPS,
    force: bool = False,
) -> None:
    """Take a bar through start, an update per value and finish.

    A started bar stays registered with the shared stream wrapper until
    it finishes, so the bar is finished when a step fails as well.
    """
    try:
        bar.start()
        for value in values:
            bar.update(value, force=force)
    finally:
        bar.finish()


def _iterate(
    bar: progressbar.ProgressBar,
    items: collections.abc.Iterable[int] = ITEMS,
) -> None:
    """Loop over the items through the bar, which starts and finishes it."""
    for _ in bar(items):
        pass


def _redirected(
    values: collections.abc.Iterable[int], force: bool = False
) -> None:
    """Run a bar that captures stdout, then put stdout back as it was.

    The bar hands back the stdout that was there when progressbar was
    imported, which is another one when a caller swapped it since. The
    case prints nothing, because that text would reach the real stdout.
    """
    stdout: typing.TextIO = sys.stdout
    try:
        _run(_bar(redirect_stdout=True), values, force)
    finally:
        sys.stdout = stdout


def _next_all() -> None:
    """Call `next()` on a bar until its iterable runs out."""
    bar: progressbar.ProgressBar = _bar()(ITEMS)
    try:
        while True:
            next(bar)
    except StopIteration:
        return
    finally:
        bar.finish(dirty=True)


def _started_bar(
    max_value: int | None = MAX_VALUE, **kwargs: typing.Any
) -> progressbar.ProgressBar:
    """Return a fresh bar that has drawn its first line."""
    return _bar(max_value, **kwargs).start()


def _start(bar: progressbar.ProgressBar) -> None:
    """Start a bar, then drop it without a last draw."""
    bar.start()
    bar.finish(dirty=True)


def _update(
    bar: progressbar.ProgressBar,
    values: collections.abc.Iterable[int] = STEPS,
    force: bool = False,
) -> None:
    """Update a started bar per value, then drop it without a last draw."""
    try:
        for value in values:
            bar.update(value, force=force)
    finally:
        bar.finish(dirty=True)


def _increment(
    bar: progressbar.ProgressBar,
    steps: int = MAX_VALUE,
    force: bool = False,
) -> None:
    """Move a started bar up by one per step, then drop it."""
    try:
        for _ in range(steps):
            bar.increment(force=force)
    finally:
        bar.finish(dirty=True)


def _add(bar: progressbar.ProgressBar) -> None:
    """Move a started bar up with `+=` per item, then drop it."""
    try:
        for _ in ITEMS:
            bar += 1
    finally:
        bar.finish(dirty=True)


def _context() -> None:
    """Update a bar inside a with block, which finishes it on the way out."""
    with _bar() as bar:
        for value in STEPS:
            bar.update(value)


def _stopped(bar: progressbar.ProgressBar) -> progressbar.ProgressBar:
    """Start a bar, move it halfway and finish it where it stands.

    A finished bar is registered nowhere, so the cases that only read a
    bar share one.
    """
    bar.start()
    bar.update(HALFWAY)
    bar.finish(dirty=True)
    return bar


def _empty(stream: typing.TextIO) -> None:
    """Empty an in-memory stream, so that it does not grow between calls."""
    stream.seek(0)
    stream.truncate()


def _write_line(bar: progressbar.ProgressBar) -> None:
    """Format the line of a bar and write it, then empty its stream.

    The mixin method is called on the class, which leaves out the update
    gate and the redirect of ProgressBar in front of it.
    """
    progressbar.bar.DefaultFdMixin.update(bar)
    _empty(bar.fd)


def _currval(bar: progressbar.ProgressBar) -> float:
    """Read the deprecated alias of `value` with its warning silenced."""
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', DeprecationWarning)
        return bar.currval


#: Halfway and finished: reading these bars changes nothing.
HALFWAY_BAR: progressbar.ProgressBar = _stopped(_bar())
UNKNOWN_BAR: progressbar.ProgressBar = _stopped(_bar(None))
#: Never started, so that `init()` resets the same state on every call.
IDLE_BAR: progressbar.ProgressBar = _bar()
#: A download of one mebibyte that arrives in chunks of eight kibibytes.
TRANSFER_SIZE: int = 1024 * 1024
CHUNKS: range = range(8192, TRANSFER_SIZE + 1, 8192)


def _transfer_bar(
    max_value: int | None = TRANSFER_SIZE,
) -> progressbar.DataTransferBar:
    """Return a fresh bar that counts bytes into its own stream."""
    return progressbar.DataTransferBar(max_value=max_value, fd=io.StringIO())


def _fast_bar(max_value: int | None = None) -> progressbar.FastProgressBar:
    """Return a fresh bar that draws its line without widgets."""
    return progressbar.FastProgressBar(max_value=max_value, fd=io.StringIO())


def _copy_arguments() -> list[str]:
    """Write a kibibyte to a temporary directory, for a quiet copy of it.

    The arguments are the ones the tests of the command pass. Without
    `--quiet` the bar of the command draws on the real stderr, which a
    case may not do. The directory goes when the interpreter exits.
    """
    directory: pathlib.Path = pathlib.Path(
        tempfile.mkdtemp(prefix='progressbar-workload-')
    )
    atexit.register(shutil.rmtree, directory, ignore_errors=True)
    source: pathlib.Path = directory / 'data.bin'
    source.write_bytes(b'x' * 1024)
    return ['--quiet', str(source), '-o', str(directory / 'out.bin')]


HALFWAY_TRANSFER: progressbar.ProgressBar = _stopped(_transfer_bar())
UNKNOWN_TRANSFER: progressbar.ProgressBar = _stopped(_transfer_bar(None))
COPY_ARGUMENTS: list[str] = _copy_arguments()
#: Never written to: the terminal checks only ask it what it is.
STREAM: io.StringIO = io.StringIO()
LABELS: tuple[str, str] = ('spam', 'eggs')
MESSAGE: str = 'spam and eggs'


#: A render loop sleeps `update_interval` between two frames, a sixtieth
#: of a second by default. A case may not sleep, so a loop that runs in
#: the case itself gets no interval.
NO_INTERVAL: float = 0.0
#: A render thread without an interval keeps taking the interpreter lock
#: back, and the case then waits for it for milliseconds at a time. A
#: sleep of ten microseconds is enough to let the case run on.
THREAD_INTERVAL: float = 0.00001


def _multibar(
    bars: collections.abc.Mapping[str, progressbar.ProgressBar] | None = None,
    update_interval: float = NO_INTERVAL,
) -> progressbar.MultiBar:
    """Return a fresh multibar that draws into its own stream."""
    return progressbar.MultiBar(
        bars, fd=io.StringIO(), update_interval=update_interval
    )


def _set_item() -> None:
    """Add a bar to a fresh multibar under its label."""
    multibar: progressbar.MultiBar = _multibar()
    multibar['spam'] = MEMBERS['spam']


def _merge() -> None:
    """Add two bars to a fresh multibar with `|=`."""
    multibar: progressbar.MultiBar = _multibar()
    multibar |= MEMBERS


def _delete() -> None:
    """Take a bar out of a fresh multibar with `del`."""
    multibar: progressbar.MultiBar = _multibar(MEMBERS)
    del multibar['spam']


def _print() -> None:
    """Print a line above the bars of the board, then empty its stream."""
    BOARD.print(MESSAGE)
    _empty(BOARD.fd)


def _flush() -> None:
    """Flush a line that waits in the buffer of the board to its stream."""
    BOARD.print(MESSAGE, flush=False)
    BOARD.flush()
    _empty(BOARD.fd)


def _working_multibar(
    update_interval: float = NO_INTERVAL,
) -> progressbar.MultiBar:
    """Return a fresh multibar whose two bars are started and halfway."""
    multibar: progressbar.MultiBar = _multibar(None, update_interval)
    for label in LABELS:
        bar: progressbar.ProgressBar = _bar()
        multibar[label] = bar
        bar.update(HALFWAY)
    return multibar


def _finished_multibar(
    update_interval: float = NO_INTERVAL,
) -> progressbar.MultiBar:
    """Return a fresh multibar whose two bars have finished.

    A render loop returns once every bar has finished, and waits for
    ever on one that has not.
    """
    multibar: progressbar.MultiBar = _working_multibar(update_interval)
    for bar in multibar.values():
        bar.finish()
    return multibar


def _render() -> None:
    """Draw one frame of two working bars, then drop the bars."""
    multibar: progressbar.MultiBar = _working_multibar()
    try:
        multibar.render()
    finally:
        for bar in multibar.values():
            bar.finish(dirty=True)


def _join() -> None:
    """Start the render thread and wait until it has seen the bars finish."""
    multibar: progressbar.MultiBar = _finished_multibar(THREAD_INTERVAL)
    multibar.start()
    multibar.join()


def _enter() -> None:
    """Enter a multibar, which starts its render thread, then stop it."""
    multibar: progressbar.MultiBar = _multibar(None, THREAD_INTERVAL)
    multibar.__enter__()
    multibar.stop()


def _exit(error: BaseException | None = None) -> None:
    """Leave a multibar whose render thread runs, with an error or without."""
    multibar: progressbar.MultiBar = _finished_multibar(THREAD_INTERVAL)
    multibar.start()
    multibar.__exit__(None if error is None else type(error), error, None)


def _multibar_block() -> None:
    """Drive two named bars in a with block, as the README does."""
    with _multibar(None, THREAD_INTERVAL) as multibar:
        spam: progressbar.ProgressBar = multibar['spam']
        eggs: progressbar.ProgressBar = multibar['eggs']
        spam.max_value = MAX_VALUE
        eggs.max_value = MAX_VALUE
        for value in STEPS:
            spam.update(value)
            eggs.update(value)
        spam.finish()
        eggs.finish()


#: Never started, so that they can join one multibar after another.
MEMBERS: dict[str, progressbar.ProgressBar] = {
    label: _bar() for label in LABELS
}
#: Two waiting bars, drawn once: the multibar that the reading cases share.
BOARD: progressbar.MultiBar = _multibar({label: _bar() for label in LABELS})
BOARD.render()
_empty(BOARD.fd)
#: The hot loop: after a few calls the update gate skips nearly every one.
LONG_VALUE: int = 2000
LONG_ITEMS: range = range(LONG_VALUE)
LONG_STEPS: range = range(1, LONG_VALUE + 1)
#: The exception a with block hands to `__exit__`.
ERROR: ValueError = ValueError('spam')
#: Nothing changes when a NullBar starts or updates, so one bar serves.
NULL_BAR: progressbar.NullBar = _null_bar()

_GROUP_1: dict[str, collections.abc.Callable[[], object]] = {
    'progressbar.bar.NullBar': lambda: _iterate(_null_bar()),
    'progressbar.bar.NullBar.start': lambda: NULL_BAR.start(),
    'progressbar.bar.NullBar.update': lambda: NULL_BAR.update(HALFWAY),
    'progressbar.bar.NullBar.finish': lambda: _null_bar().finish(),
    'progressbar.bar.ProgressBar': lambda: _iterate(_bar(None)),
    'progressbar.bar.ProgressBar [manual]': lambda: _run(_bar()),
    'progressbar.bar.ProgressBar [long loop]': lambda: _iterate(
        _bar(None), LONG_ITEMS
    ),
    'progressbar.bar.ProgressBar.__call__': lambda: _bar(None)(ITEMS),
    'progressbar.bar.ProgressBar.__iter__': lambda: _iterate(_bar()),
    'progressbar.bar.ProgressBar.__iter__ [unknown length]': lambda: _iterate(
        _bar(None), iter(ITEMS)
    ),
    'progressbar.bar.ProgressBar.__next__': _next_all,
    'progressbar.bar.ProgressBar.__enter__': _context,
    'progressbar.bar.ProgressBar.__exit__': lambda: _started_bar().__exit__(
        None, None, None
    ),
    'progressbar.bar.ProgressBar.__exit__ [exception]': lambda: (
        _started_bar().__exit__(ValueError, ERROR, None)
    ),
    'progressbar.bar.ProgressBar.__iadd__': lambda: _add(_started_bar()),
    'progressbar.bar.ProgressBar.increment': lambda: _increment(
        _started_bar()
    ),
    'progressbar.bar.ProgressBar.increment [force]': lambda: _increment(
        _started_bar(), len(FORCED_STEPS), force=True
    ),
    'progressbar.bar.ProgressBar.update': lambda: _update(_started_bar()),
    'progressbar.bar.ProgressBar.update [force]': lambda: _update(
        _started_bar(), FORCED_STEPS, force=True
    ),
    'progressbar.bar.ProgressBar.update [long loop]': lambda: _update(
        _started_bar(LONG_VALUE), LONG_STEPS
    ),
    'progressbar.bar.ProgressBar.start': lambda: _start(_bar()),
    'progressbar.bar.ProgressBar.finish': lambda: _started_bar().finish(),
    'progressbar.bar.ProgressBar.finish [dirty]': lambda: (
        _started_bar().finish(dirty=True)
    ),
    'progressbar.bar.ProgressBar.init': lambda: IDLE_BAR.init(),
    'progressbar.bar.ProgressBar.percentage': lambda: HALFWAY_BAR.percentage,
    'progressbar.bar.ProgressBar.data': lambda: HALFWAY_BAR.data(),
    'progressbar.bar.ProgressBar.default_widgets': lambda: (
        HALFWAY_BAR.default_widgets()
    ),
    'progressbar.bar.ProgressBar.default_widgets [unknown length]': lambda: (
        UNKNOWN_BAR.default_widgets()
    ),
    'progressbar.bar.ProgressBar.dynamic_messages': lambda: (
        HALFWAY_BAR.dynamic_messages
    ),
    'progressbar.bar.ProgressBar.currval': lambda: _currval(HALFWAY_BAR),
    'progressbar.bar.DefaultFdMixin': lambda: _run(
        _bar(), FORCED_STEPS, force=True
    ),
    'progressbar.bar.DefaultFdMixin [no line breaks]': lambda: _run(
        _bar(line_breaks=False), FORCED_STEPS, force=True
    ),
    'progressbar.bar.DefaultFdMixin.update': lambda: _write_line(HALFWAY_BAR),
    'progressbar.bar.DefaultFdMixin.finish': lambda: _started_bar(
        line_breaks=False
    ).finish(),
    'progressbar.bar.StdRedirectMixin': lambda: _redirected(STEPS),
    'progressbar.bar.StdRedirectMixin.update': lambda: _redirected(
        FORCED_STEPS, force=True
    ),
    'progressbar.bar.DataTransferBar': lambda: _run(_transfer_bar(), CHUNKS),
    'progressbar.bar.DataTransferBar [unknown length]': lambda: _run(
        _transfer_bar(None), CHUNKS
    ),
    'progressbar.bar.DataTransferBar.default_widgets': lambda: (
        HALFWAY_TRANSFER.default_widgets()
    ),
    'progressbar.bar.DataTransferBar.default_widgets [unknown length]': (
        lambda: UNKNOWN_TRANSFER.default_widgets()
    ),
    'progressbar.fast.FastProgressBar': lambda: _iterate(_fast_bar()),
    'progressbar.fast.FastProgressBar [unknown length]': lambda: _iterate(
        _fast_bar(), iter(ITEMS)
    ),
    'progressbar.fast.FastProgressBar [force]': lambda: _run(
        _fast_bar(MAX_VALUE), FORCED_STEPS, force=True
    ),
    'progressbar.env.ColorSupport': lambda: progressbar.env.ColorSupport(256),
    'progressbar.env.ColorSupport [enable_colors]': lambda: _run(
        _bar(enable_colors=progressbar.env.ColorSupport.XTERM_256),
        FORCED_STEPS,
        force=True,
    ),
    'progressbar.env.ColorSupport.from_env': lambda: (
        progressbar.env.ColorSupport.from_env()
    ),
    'progressbar.env.is_ansi_terminal': lambda: (
        progressbar.env.is_ansi_terminal(STREAM)
    ),
    'progressbar.env.is_terminal': lambda: progressbar.env.is_terminal(STREAM),
    'progressbar.env.is_terminal [known]': lambda: progressbar.env.is_terminal(
        STREAM, True
    ),
    'progressbar.__main__.main': lambda: progressbar.__main__.main(
        COPY_ARGUMENTS
    ),
    'progressbar.multi.MultiBar.__setitem__': _set_item,
    'progressbar.multi.MultiBar.__ior__': _merge,
    'progressbar.multi.MultiBar.__getitem__': lambda: _multibar()['spam'],
    'progressbar.multi.MultiBar.__getitem__ [existing]': lambda: BOARD['spam'],
    'progressbar.multi.MultiBar.__delitem__': _delete,
    'progressbar.multi.MultiBar.pop': lambda: _multibar(MEMBERS).pop('spam'),
    'progressbar.multi.MultiBar.popitem': lambda: _multibar(MEMBERS).popitem(),
    'progressbar.multi.MultiBar.clear': lambda: _multibar(MEMBERS).clear(),
    'progressbar.multi.MultiBar.get_sorted_bars': lambda: (
        BOARD.get_sorted_bars()
    ),
    'progressbar.multi.MultiBar.print': _print,
    'progressbar.multi.MultiBar.flush': _flush,
    'progressbar.multi.MultiBar': _multibar_block,
    'progressbar.multi.MultiBar.__enter__': _enter,
    'progressbar.multi.MultiBar.__exit__': _exit,
    'progressbar.multi.MultiBar.__exit__ [exception]': lambda: _exit(ERROR),
    'progressbar.multi.MultiBar.join': _join,
    'progressbar.multi.MultiBar.render': _render,
    'progressbar.multi.MultiBar.run': lambda: _finished_multibar().run(),
}


# set-up at module level, outside the lambdas, is not timed

# `progressbar.terminal.base` as an attribute is `progressbar.base`, because
# the star import of `terminal.stream` overwrites the name, so the module
# is taken from the import system instead.
_terminal: types.ModuleType = importlib.import_module(
    'progressbar.terminal.base'
)
_colors: types.ModuleType = importlib.import_module(
    'progressbar.terminal.colors'
)

_RED_RGB: progressbar.terminal.RGB = _terminal.RGB(255, 0, 0)
_RED_HSL: progressbar.terminal.HSL = _terminal.HSL(0, 100, 50)
_RED: progressbar.terminal.Color = _colors.red
_YELLOW: progressbar.terminal.Color = _colors.yellow
_GREEN: progressbar.terminal.Color = _colors.green
_STOPS: tuple[progressbar.terminal.Color, ...] = (_RED, _YELLOW, _GREEN)

# The gradient that the default widgets colour their text with.
_GRADIENT: progressbar.terminal.ColorGradient = _colors.gradient
# A gradient of its own for the assignments, so the shared one keeps its
# remembered escapes.
_OWN_GRADIENT: progressbar.terminal.ColorGradient = _terminal.ColorGradient(
    *_STOPS
)
_SNAP_GRADIENT: progressbar.terminal.ColorGradient = _terminal.ColorGradient(
    _RED, _YELLOW, interpolate=None
)
_COLOR_BASE: progressbar.terminal.ColorBase = _terminal.ColorBase()
# The colour wheel that `AnimatedMarker` cycles through.
_RAINBOW: progressbar.terminal.HueGradient = _colors.rainbow
_RED_FOREGROUND: progressbar.terminal.SGRColor = _terminal.SGRColor(
    _RED, 38, 39
)


def _unimplemented_get_color() -> progressbar.terminal.Color | None:
    """Call `ColorBase.get_color`, which raises on every call in 4.7.1."""
    try:
        return _COLOR_BASE.get_color(0.5)
    except NotImplementedError:
        return None


def _assign_colors() -> None:
    """Assign the stops of a gradient, which drops its remembered escapes."""
    _OWN_GRADIENT.colors = _STOPS


def _assign_interpolate() -> None:
    """Assign the blend of a gradient, which drops its remembered escapes."""
    _OWN_GRADIENT.interpolate = _terminal.Colors.interpolate


def _register_red(
    hls: progressbar.terminal.HSL | None = None,
    name: str | None = None,
    xterm: int | None = None,
) -> progressbar.terminal.Color:
    """Register red once more and take the new entry out again.

    `Colors.register` appends to tables on the class, so without the
    removal every call would leave the tables one entry longer. Red is
    registered already, which means the removal restores the tables to
    what `progressbar.terminal.colors` filled them with.
    """
    table: type[progressbar.terminal.Colors] = _terminal.Colors
    color: progressbar.terminal.Color = table.register(
        _RED_RGB, hls, name, xterm
    )
    table.by_hex[_RED_RGB.hex].pop()
    table.by_rgb[_RED_RGB].pop()
    table.by_hls[color.hls].pop()
    if name is not None:
        table.by_name[name].pop()
        table.by_lowername[name.lower()].pop()
    if xterm is not None:
        table.by_xterm[xterm] = _RED
    return color


_ADAPTIVE_ETA: progressbar.widgets.AdaptiveETA = (
    progressbar.widgets.AdaptiveETA()
)
_ADAPTIVE_SPEED: progressbar.widgets.AdaptiveTransferSpeed = (
    progressbar.widgets.AdaptiveTransferSpeed()
)
_MARKER: progressbar.widgets.AnimatedMarker = (
    progressbar.widgets.AnimatedMarker()
)
_BAR_WIDGET: progressbar.widgets.Bar = progressbar.widgets.Bar()
_BOUNCING_BAR: progressbar.widgets.BouncingBar = (
    progressbar.widgets.BouncingBar()
)
_COUNTER: progressbar.widgets.Counter = progressbar.widgets.Counter()


class _Label(progressbar.widgets.ColoredMixin, progressbar.widgets.WidgetBase):
    """A widget that takes its colours from `ColoredMixin`.

    `_apply_colors` is the method of `WidgetBase` that reads the colours
    of the mixin, and the release's own widgets call it the same way.
    """

    def __call__(
        self,
        progress: progressbar.bar.ProgressBarMixinBase,
        data: progressbar.widgets.Data,
    ) -> str:
        """Return a fixed text in the colours of the mixin."""
        return self._apply_colors('spam', data)


class _Ruler(progressbar.widgets.AutoWidthWidgetBase):
    """The smallest widget that fills the width it is given."""

    def __call__(
        self,
        progress: progressbar.bar.ProgressBarMixinBase,
        data: progressbar.widgets.Data,
        width: int = 0,
    ) -> str:
        """Return a line of dashes of the given width."""
        return '-' * width


def _take_samples(bar: progressbar.ProgressBar) -> None:
    """Let the adaptive widgets record the bar's value and update time."""
    _ADAPTIVE_ETA(bar, bar.data())
    _ADAPTIVE_SPEED(bar, bar.data())


def _sampled_bar() -> progressbar.ProgressBar:
    """Return a started bar at 50 of 100 that has run for five seconds.

    The adaptive widgets keep their samples on the bar and take a new one
    only when the last update is more than 100 ms after the previous
    sample. The two updates are stamped one second apart, the way the
    `SamplesMixin` docstring moves `last_update_time`, so the widgets
    have a speed to report and the timed calls add no sample.
    """
    bar: progressbar.ProgressBar = progressbar.ProgressBar(
        max_value=100, fd=io.StringIO(), term_width=80
    )
    moment: datetime.datetime = datetime.datetime.now().replace(microsecond=0)
    bar.start()
    bar.update(40, force=True)
    bar.start_time = moment - datetime.timedelta(seconds=5)
    bar.last_update_time = moment - datetime.timedelta(seconds=1)
    _take_samples(bar)
    bar.update(50, force=True)
    bar.last_update_time = moment
    _take_samples(bar)
    return bar


_PROGRESS: progressbar.ProgressBar = _sampled_bar()
# What the bar hands to every widget on a redraw. A widget writes into
# it, so each case passes a copy.
_DATA: progressbar.widgets.Data = _PROGRESS.data()


def _show(widget: progressbar.widgets.WidgetBase) -> str:
    """Draw a bar of one widget at the start, at 5 of 10 and at the end."""
    output: io.StringIO = io.StringIO()
    bar: progressbar.ProgressBar = progressbar.ProgressBar(
        widgets=[widget], max_value=10, fd=output, term_width=30
    )
    with bar:
        bar.update(5, force=True)
    return output.getvalue()


def _memory_bar() -> progressbar.ProgressBar:
    """Return a new bar that writes to memory."""
    return progressbar.ProgressBar(
        max_value=10, fd=io.StringIO(), term_width=80
    )


def _memory_multibar() -> progressbar.MultiBar:
    """Return a new multibar that writes to memory.

    The render thread sleeps `update_interval` between two frames and
    `stop` waits for that sleep to end. The default of 1/60 s would make
    every start and stop take 17 ms, so the interval is 0.1 ms here.
    """
    return progressbar.MultiBar(fd=io.StringIO(), update_interval=0.0001)


def _start_and_stop() -> None:
    """Start the render thread of a multibar and stop it again.

    Neither call can be timed alone: a started multibar has to be stopped
    before the case returns, and `stop` does nothing without a thread.
    """
    multibar: progressbar.MultiBar = _memory_multibar()
    multibar.start()
    multibar.stop()


_MULTIBAR: progressbar.MultiBar = _memory_multibar()
_MULTIBAR['spam'] = _memory_bar()


_GROUP_2: dict[str, collections.abc.Callable[[], object]] = {
    'progressbar.terminal.base.CSI': lambda: str(_terminal.CSI('H', 1, 1)),
    'progressbar.terminal.base.CSI.__call__': lambda: _terminal.UP(3),
    'progressbar.terminal.base.CSINoArg': lambda: _terminal.CSINoArg('2K')(),
    'progressbar.terminal.base.Color': lambda: str(
        _terminal.Color(_RED_RGB, _RED_HSL, 'red', 9)
    ),
    'progressbar.terminal.base.Color.__call__': lambda: _RED('spam'),
    'progressbar.terminal.base.Color.__repr__': lambda: repr(_RED),
    'progressbar.terminal.base.Color.ansi': lambda: _RED.ansi,
    'progressbar.terminal.base.Color.bg': lambda: _RED.bg('spam'),
    'progressbar.terminal.base.Color.fg': lambda: _RED.fg('spam'),
    'progressbar.terminal.base.Color.interpolate': lambda: _RED.interpolate(
        _GREEN, 0.5
    ),
    'progressbar.terminal.base.Color.underline': lambda: _RED.underline(
        'spam'
    ),
    'progressbar.terminal.base.ColorBase': lambda: _terminal.ColorBase(),
    'progressbar.terminal.base.ColorBase.get_color': _unimplemented_get_color,
    'progressbar.terminal.base.ColorGradient': lambda: _terminal.ColorGradient(
        _RED, _YELLOW, _GREEN
    ).get_color(0.5),
    'progressbar.terminal.base.ColorGradient.__call__': lambda: _GRADIENT(0.5),
    'progressbar.terminal.base.ColorGradient.colors': lambda: _GRADIENT.colors,
    'progressbar.terminal.base.ColorGradient.colors [assign]': _assign_colors,
    'progressbar.terminal.base.ColorGradient.get_color': lambda: (
        _GRADIENT.get_color(0.5)
    ),
    'progressbar.terminal.base.ColorGradient.get_color [no blend]': lambda: (
        _SNAP_GRADIENT.get_color(0.5)
    ),
    'progressbar.terminal.base.ColorGradient.interpolate': lambda: (
        _GRADIENT.interpolate
    ),
    'progressbar.terminal.base.ColorGradient.interpolate [assign]': (
        _assign_interpolate
    ),
    'progressbar.terminal.base.Colors': lambda: (
        _terminal.Colors.by_lowername.get('red')
    ),
    'progressbar.terminal.base.Colors.interpolate': lambda: (
        _terminal.Colors.interpolate(_RED, _GREEN, 0.5)
    ),
    # The call that `progressbar.terminal.colors` makes for every colour.
    'progressbar.terminal.base.Colors.register': lambda: _register_red(
        _RED_HSL, 'Red', 9
    ),
    'progressbar.terminal.base.Colors.register [rgb only]': _register_red,
    'progressbar.terminal.base.HueGradient': lambda: (
        _terminal.HueGradient().get_color(0.25)
    ),
    'progressbar.terminal.base.HueGradient.get_color': lambda: (
        _RAINBOW.get_color(0.25)
    ),
    'progressbar.terminal.base.SGR': lambda: _terminal.SGR(1, 22)('spam'),
    'progressbar.terminal.base.SGRColor': lambda: _terminal.SGRColor(
        _RED, 38, 39
    )('spam'),
    'progressbar.terminal.base.SGRColor.__call__': lambda: _RED_FOREGROUND(
        'spam'
    ),
    'progressbar.terminal.base.WindowsColor': lambda: _terminal.WindowsColor(
        _RED
    )('spam'),
    'progressbar.terminal.base.apply_colors': lambda: _terminal.apply_colors(
        'spam', 50.0, fg=_GRADIENT
    ),
    'progressbar.terminal.base.apply_colors [fg and bg]': lambda: (
        _terminal.apply_colors('spam', 50.0, fg=_RED, bg=_YELLOW)
    ),
    'progressbar.terminal.base.apply_colors [no percentage]': lambda: (
        _terminal.apply_colors('spam', None, fg_none=_YELLOW)
    ),
    'progressbar.terminal.base.clear_line': lambda: _terminal.clear_line(1),
    'progressbar.terminal.base.get_color': lambda: _terminal.get_color(
        0.5, _GRADIENT
    ),
    'progressbar.terminal.base.get_color [plain colour]': lambda: (
        _terminal.get_color(0.5, _RED)
    ),
    'progressbar.widgets.AbsoluteETA': lambda: _show(
        progressbar.widgets.AbsoluteETA()
    ),
    'progressbar.widgets.AdaptiveETA': lambda: _show(
        progressbar.widgets.AdaptiveETA()
    ),
    'progressbar.widgets.AdaptiveETA.__call__': lambda: _ADAPTIVE_ETA(
        _PROGRESS, dict(_DATA)
    ),
    'progressbar.widgets.AdaptiveTransferSpeed': lambda: _show(
        progressbar.widgets.AdaptiveTransferSpeed()
    ),
    'progressbar.widgets.AdaptiveTransferSpeed.__call__': lambda: (
        _ADAPTIVE_SPEED(_PROGRESS, dict(_DATA))
    ),
    'progressbar.widgets.AnimatedMarker': lambda: _show(
        progressbar.widgets.AnimatedMarker()
    ),
    'progressbar.widgets.AnimatedMarker.__call__': lambda: _MARKER(
        _PROGRESS, dict(_DATA)
    ),
    # An abstract base: the case draws the smallest subclass of it.
    'progressbar.widgets.AutoWidthWidgetBase': lambda: _show(_Ruler()),
    'progressbar.widgets.Bar': lambda: _show(progressbar.widgets.Bar()),
    'progressbar.widgets.Bar.__call__': lambda: _BAR_WIDGET(
        _PROGRESS, dict(_DATA), 40
    ),
    'progressbar.widgets.BouncingBar': lambda: _show(
        progressbar.widgets.BouncingBar()
    ),
    'progressbar.widgets.BouncingBar.__call__': lambda: _BOUNCING_BAR(
        _PROGRESS, dict(_DATA), 40
    ),
    # A mixin: the case draws a widget that takes its colours from it.
    'progressbar.widgets.ColoredMixin': lambda: _show(_Label()),
    'progressbar.widgets.Counter': lambda: _show(
        progressbar.widgets.Counter()
    ),
    'progressbar.widgets.Counter.__call__': lambda: _COUNTER(
        _PROGRESS, dict(_DATA)
    ),
    'progressbar.widgets.CurrentTime': lambda: _show(
        progressbar.widgets.CurrentTime()
    ),
    'progressbar.multi.MultiBar.setdefault': lambda: (
        _memory_multibar().setdefault('spam', _memory_bar())
    ),
    'progressbar.multi.MultiBar.setdefault [present]': lambda: (
        _MULTIBAR.setdefault('spam')
    ),
    'progressbar.multi.MultiBar.start': _start_and_stop,
    'progressbar.multi.MultiBar.stop': _start_and_stop,
    'progressbar.multi.MultiBar.update': lambda: _memory_multibar().update(
        {'spam': _memory_bar(), 'eggs': _memory_bar()}
    ),
    'progressbar.shortcuts.progressbar': lambda: list(
        progressbar.shortcuts.progressbar(range(100), fd=io.StringIO())
    ),
    # `fast=False` takes the widget bar instead of `FastProgressBar`.
    'progressbar.shortcuts.progressbar [full bar]': lambda: list(
        progressbar.shortcuts.progressbar(
            range(100), fd=io.StringIO(), fast=False
        )
    ),
}


# set-up at module level, outside the lambdas, is not timed

_TERM_WIDTH: int = 80
_ELAPSED: datetime.timedelta = datetime.timedelta(seconds=30)

# Four ranges of one whole: done, processing, scheduled and not started.
_AMOUNTS: list[int] = [10, 5, 5, 5]
_RANGE_MARKERS: list[str] = [
    '\x1b[38;5;2m█\x1b[39m',
    '\x1b[38;5;3m#\x1b[39m',
    '\x1b[38;5;1m.\x1b[39m',
    ' ',
]
# 25 jobs, each a pair of its progress and its total.
_JOBS: list[list[int]] = [[step % 5, 4 + step % 7] for step in range(25)]
_STATS: dict[str, float] = {'loss': 0.25, 'batch': 12}
_SECOND: datetime.timedelta = datetime.timedelta(seconds=1)

# The values that the release's examples and tests give a bar, one entry
# per widget that reads a variable.
_VARIABLES: dict[str, typing.Any] = {
    'accuracy': 0.75,
    'amounts': _AMOUNTS,
    'jobs': _JOBS,
    'loss': 0.25,
    'postfix': 'loss=0.25',
    'stats': _STATS,
    'status': True,
}


def _render_widget(
    widget: typing.Any,
    max_value: typing.Any = 100,
    value: int = 50,
    **variables: typing.Any,
) -> str:
    """Run one widget through a whole bar and return what the bar drew.

    The bar starts, is half way after 30 seconds and finishes, which
    takes it off the list of stream listeners again.
    """
    stream: io.StringIO = io.StringIO()
    bar: progressbar.ProgressBar = progressbar.ProgressBar(
        max_value=max_value,
        widgets=[widget],
        fd=stream,
        term_width=_TERM_WIDTH,
    )
    bar.start()
    bar.start_time -= _ELAPSED
    bar.update(value, force=True, **variables)
    bar.finish()
    return stream.getvalue()


def _half_way_bar(max_value: int = 100) -> progressbar.ProgressBar:
    """Return a bar that is half way after 30 seconds.

    The release's own tests build such a bar to call a widget directly.
    The dirty finish takes the bar off the list of stream listeners and
    leaves its state alone, so a widget still sees a running bar.
    """
    bar: progressbar.ProgressBar = progressbar.ProgressBar(
        max_value=max_value,
        variables=dict(_VARIABLES),
        fd=io.StringIO(),
        term_width=_TERM_WIDTH,
    )
    bar.start()
    bar.start_time -= _ELAPSED
    bar.update(max_value // 2, force=True)
    bar.finish(dirty=True)
    return bar


# A bar of items and a bar of bytes, each with one snapshot of its data.
# A widget adds keys to the snapshot it is given, so every call gets a
# copy of its own.
_ITEMS_BAR: progressbar.ProgressBar = _half_way_bar()
_ITEMS: dict[str, typing.Any] = _ITEMS_BAR.data()
_BYTES_BAR: progressbar.ProgressBar = _half_way_bar(12_500_000)
_BYTES: dict[str, typing.Any] = _BYTES_BAR.data()

_CURRENT_TIME: widgets.CurrentTime = widgets.CurrentTime()
_DATA_SIZE: widgets.DataSize = widgets.DataSize()
_ETA: widgets.ETA = widgets.ETA()
_FILE_TRANSFER_SPEED: widgets.FileTransferSpeed = widgets.FileTransferSpeed()

_CUSTOM_TEXT_FORMAT: str = 'Spam: %(spam).1f kg, eggs: %(eggs)d'
_LABEL_FORMAT: str = 'Processed: %(value)d lines (in: %(elapsed)s)'
_LABEL_BAR_FORMAT: str = '%(value)d of %(max_value)d'


def _custom_text() -> widgets.FormatCustomText:
    """Return the custom text of the release's own example."""
    return widgets.FormatCustomText(
        _CUSTOM_TEXT_FORMAT, {'spam': 0.25, 'eggs': 0}
    )


# `update_mapping` changes the widget it is called on, so that case has
# a widget of its own.
_CUSTOM_TEXT: widgets.FormatCustomText = _custom_text()
_CUSTOM_TEXT_UPDATED: widgets.FormatCustomText = _custom_text()
_FORMAT_LABEL: widgets.FormatLabel = widgets.FormatLabel(_LABEL_FORMAT)
_FORMAT_LABEL_BAR: widgets.FormatLabelBar = widgets.FormatLabelBar(
    _LABEL_BAR_FORMAT
)
_GRANULAR_BAR: widgets.GranularBar = widgets.GranularBar()

# A job status bar keeps one marker per call until its width is used up.
# It is filled here, so that every timed call does the same work.
_JOB_STATUS_BAR: widgets.JobStatusBar = widgets.JobStatusBar('status')
for _ in range(_TERM_WIDTH):
    _JOB_STATUS_BAR(_ITEMS_BAR, dict(_ITEMS), _TERM_WIDTH)

_MULTI_PROGRESS_BAR: widgets.MultiProgressBar = widgets.MultiProgressBar(
    'jobs'
)
_MULTI_RANGE_BAR: widgets.MultiRangeBar = widgets.MultiRangeBar(
    'amounts', markers=_RANGE_MARKERS
)
_PERCENTAGE: widgets.Percentage = widgets.Percentage()
_POSTFIX: widgets.Postfix = widgets.Postfix('stats')
_POSTFIX_TEXT: widgets.Postfix = widgets.Postfix()


def _sample(
    widget: widgets.SamplesMixin, bar: progressbar.ProgressBar
) -> object:
    """Put the clock of the bar a second on and take a sample.

    A sample is only taken when the bar was drawn after the last one,
    so the release's tests set `last_update_time` in the same way. The
    widget takes a snapshot and does not read it, so any one will do.
    """
    bar.last_update_time += _SECOND
    return widget(bar, _ITEMS, True)


# The samples live on the bar, under a key per widget class. The two
# sample cases trim their window differently, so each has its own bar.
_SAMPLES: widgets.SamplesMixin = widgets.SamplesMixin()
_SAMPLES_BAR: progressbar.ProgressBar = _half_way_bar()
_SAMPLES_COUNT_BAR: progressbar.ProgressBar = _half_way_bar()
_SIMPLE_PROGRESS: widgets.SimpleProgress = widgets.SimpleProgress()
_SMOOTHING_ETA: widgets.SmoothingETA = widgets.SmoothingETA()
_UNIT_PROGRESS: widgets.UnitProgress = widgets.UnitProgress(unit='files')
_UNIT_PROGRESS_SCALED: widgets.UnitProgress = widgets.UnitProgress(
    unit='B', unit_scale=True
)
_VARIABLE: widgets.Variable = widgets.Variable('loss')

# The gradient that the README gives its download bar.
_HEALTH: progressbar.terminal.ColorGradient = (
    progressbar.terminal.ColorGradient(colors.red, colors.gold1, colors.green)
)


class _Stage(widgets.WidgetBase):
    """Name the phase of the job, as the custom widget how-to does."""

    def __call__(
        self,
        progress: progressbar.bar.ProgressBarMixinBase,
        data: widgets.Data,
    ) -> str:
        """Return the phase that goes with the current percentage."""
        percentage: float = data['percentage'] or 0.0
        phase: str = 'processing' if percentage < 85 else 'finishing'
        return f'Phase: {phase:10}'


class _Seconds(widgets.TimeSensitiveWidgetBase):
    """Show the whole seconds that the bar has run."""

    def __call__(
        self,
        progress: progressbar.bar.ProgressBarMixinBase,
        data: widgets.Data,
    ) -> str:
        """Return the elapsed time of the snapshot in seconds."""
        seconds: float = data['total_seconds_elapsed']
        return f'{seconds:.0f} s'


def _uses_colors(widget: widgets.WidgetBase) -> bool:
    """Read `uses_colors` as if for the first time.

    The property keeps its answer on the widget and `__init__` reads it
    once, so a plain read never runs it. The kept answer is dropped
    first, the way `WidgetBase.__init__` drops it.
    """
    vars(widget).pop('uses_colors', None)
    return widget.uses_colors


_GROUP_3: dict[str, collections.abc.Callable[[], object]] = {
    'progressbar.widgets.CurrentTime.__call__': lambda: _CURRENT_TIME(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.CurrentTime.current_datetime': lambda: (
        _CURRENT_TIME.current_datetime()
    ),
    'progressbar.widgets.CurrentTime.current_time': lambda: (
        _CURRENT_TIME.current_time()
    ),
    'progressbar.widgets.DataSize': lambda: _render_widget(
        widgets.DataSize(), 12_500_000, 6_250_000
    ),
    'progressbar.widgets.DataSize.__call__': lambda: _DATA_SIZE(
        _BYTES_BAR, dict(_BYTES)
    ),
    'progressbar.widgets.DynamicMessage': lambda: _render_widget(
        widgets.DynamicMessage('accuracy'), accuracy=0.75
    ),
    'progressbar.widgets.ETA': lambda: _render_widget(widgets.ETA()),
    'progressbar.widgets.ETA.__call__': lambda: _ETA(_ITEMS_BAR, dict(_ITEMS)),
    'progressbar.widgets.FileTransferSpeed': lambda: _render_widget(
        widgets.FileTransferSpeed(), 1_000_000, 500_000
    ),
    'progressbar.widgets.FileTransferSpeed.__call__': lambda: (
        _FILE_TRANSFER_SPEED(_BYTES_BAR, dict(_BYTES))
    ),
    'progressbar.widgets.FormatCustomText': lambda: _render_widget(
        _custom_text()
    ),
    'progressbar.widgets.FormatCustomText.__call__': lambda: _CUSTOM_TEXT(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.FormatCustomText.update_mapping': lambda: (
        _CUSTOM_TEXT_UPDATED.update_mapping(eggs=12)
    ),
    'progressbar.widgets.FormatLabel': lambda: _render_widget(
        widgets.FormatLabel(_LABEL_FORMAT)
    ),
    'progressbar.widgets.FormatLabel.__call__': lambda: _FORMAT_LABEL(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.FormatLabelBar': lambda: _render_widget(
        widgets.FormatLabelBar(_LABEL_BAR_FORMAT)
    ),
    'progressbar.widgets.FormatLabelBar.__call__': lambda: _FORMAT_LABEL_BAR(
        _ITEMS_BAR, dict(_ITEMS), _TERM_WIDTH
    ),
    'progressbar.widgets.GranularBar': lambda: _render_widget(
        widgets.GranularBar()
    ),
    'progressbar.widgets.GranularBar.__call__': lambda: _GRANULAR_BAR(
        _ITEMS_BAR, dict(_ITEMS), _TERM_WIDTH
    ),
    'progressbar.widgets.JobStatusBar': lambda: _render_widget(
        widgets.JobStatusBar('status'), status=True
    ),
    'progressbar.widgets.JobStatusBar.__call__': lambda: _JOB_STATUS_BAR(
        _ITEMS_BAR, dict(_ITEMS), _TERM_WIDTH
    ),
    'progressbar.widgets.JobStatusBar.get_job_markers': lambda: (
        _JOB_STATUS_BAR.get_job_markers(_ITEMS_BAR)
    ),
    'progressbar.widgets.MultiProgressBar': lambda: _render_widget(
        widgets.MultiProgressBar('jobs'), jobs=_JOBS
    ),
    # The three getters below read the snapshot and add nothing to it,
    # so they get the snapshot itself.
    'progressbar.widgets.MultiProgressBar.get_values': lambda: (
        _MULTI_PROGRESS_BAR.get_values(_ITEMS_BAR, _ITEMS)
    ),
    'progressbar.widgets.MultiRangeBar': lambda: _render_widget(
        widgets.MultiRangeBar('amounts', markers=_RANGE_MARKERS),
        amounts=_AMOUNTS,
    ),
    'progressbar.widgets.MultiRangeBar.__call__': lambda: _MULTI_RANGE_BAR(
        _ITEMS_BAR, dict(_ITEMS), _TERM_WIDTH
    ),
    'progressbar.widgets.MultiRangeBar.get_values': lambda: (
        _MULTI_RANGE_BAR.get_values(_ITEMS_BAR, _ITEMS)
    ),
    'progressbar.widgets.Percentage': lambda: _render_widget(
        widgets.Percentage()
    ),
    'progressbar.widgets.Percentage.get_format': lambda: (
        _PERCENTAGE.get_format(_ITEMS_BAR, _ITEMS)
    ),
    'progressbar.widgets.PercentageLabelBar': lambda: _render_widget(
        widgets.PercentageLabelBar()
    ),
    'progressbar.widgets.Postfix': lambda: _render_widget(
        widgets.Postfix('stats'), stats=_STATS
    ),
    'progressbar.widgets.Postfix.__call__': lambda: _POSTFIX(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.Postfix.__call__ [string]': lambda: _POSTFIX_TEXT(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.ReverseBar': lambda: _render_widget(
        widgets.ReverseBar()
    ),
    'progressbar.widgets.SamplesMixin': lambda: _sample(
        widgets.SamplesMixin(samples=5), _SAMPLES_COUNT_BAR
    ),
    'progressbar.widgets.SamplesMixin.__call__': lambda: _sample(
        _SAMPLES, _SAMPLES_BAR
    ),
    'progressbar.widgets.SamplesMixin.get_sample_times': lambda: (
        _SAMPLES.get_sample_times(_SAMPLES_BAR, _ITEMS)
    ),
    'progressbar.widgets.SamplesMixin.get_sample_values': lambda: (
        _SAMPLES.get_sample_values(_SAMPLES_BAR, _ITEMS)
    ),
    'progressbar.widgets.SimpleProgress': lambda: _render_widget(
        widgets.SimpleProgress()
    ),
    'progressbar.widgets.SimpleProgress.__call__': lambda: _SIMPLE_PROGRESS(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.SmoothingETA': lambda: _render_widget(
        widgets.SmoothingETA()
    ),
    'progressbar.widgets.SmoothingETA.__call__': lambda: _SMOOTHING_ETA(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    # A fixed colour is the one a bar of unknown length is drawn in.
    'progressbar.widgets.TFixedColors': lambda: _render_widget(
        widgets.BouncingBar(
            fixed_colors=widgets.TFixedColors(
                fg_none=colors.yellow, bg_none=None
            )
        ),
        progressbar.UnknownLength,
    ),
    'progressbar.widgets.TGradientColors': lambda: _render_widget(
        widgets.Bar(
            gradient_colors=widgets.TGradientColors(fg=_HEALTH, bg=None)
        )
    ),
    'progressbar.widgets.TimeSensitiveWidgetBase': lambda: _render_widget(
        _Seconds()
    ),
    'progressbar.widgets.Timer': lambda: _render_widget(widgets.Timer()),
    'progressbar.widgets.UnitProgress': lambda: _render_widget(
        widgets.UnitProgress(unit='files')
    ),
    'progressbar.widgets.UnitProgress.__call__': lambda: _UNIT_PROGRESS(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.UnitProgress.__call__ [scaled]': lambda: (
        _UNIT_PROGRESS_SCALED(_BYTES_BAR, dict(_BYTES))
    ),
    'progressbar.widgets.Variable': lambda: _render_widget(
        widgets.Variable('loss'), loss=0.25
    ),
    'progressbar.widgets.Variable.__call__': lambda: _VARIABLE(
        _ITEMS_BAR, dict(_ITEMS)
    ),
    'progressbar.widgets.WidgetBase': lambda: _render_widget(_Stage()),
    'progressbar.widgets.WidgetBase.uses_colors': lambda: _uses_colors(
        _PERCENTAGE
    ),
    'progressbar.widgets.WidgetBase.uses_colors [no colours]': lambda: (
        _uses_colors(_DATA_SIZE)
    ),
}

WORKLOAD: dict[str, collections.abc.Callable[[], object]] = {
    **_GROUP_1,
    **_GROUP_2,
    **_GROUP_3,
}
