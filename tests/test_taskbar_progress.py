"""Tests for the ``OSC 9;4`` terminal taskbar progress reporting."""

from __future__ import annotations

import io
import re

import pytest

import progressbar
from progressbar.terminal import TaskbarProgressState, set_taskbar_progress

#: Matches a rendered taskbar sequence, capturing ``<state>;<percent>``.
SEQUENCE_RE: re.Pattern[str] = re.compile(r'\x1b\]9;4;(\d+;\d+)\x1b\\')


def taskbar_sequences(text: str) -> list[str]:
    """Return every ``<state>;<percent>`` pair in `text`, in order."""
    return SEQUENCE_RE.findall(text)


def test_set_taskbar_progress_rendering() -> None:
    assert set_taskbar_progress(TaskbarProgressState.NORMAL, 42) == (
        '\x1b]9;4;1;42\x1b\\'
    )
    assert set_taskbar_progress(TaskbarProgressState.CLEAR) == (
        '\x1b]9;4;0;0\x1b\\'
    )
    assert set_taskbar_progress(TaskbarProgressState.INDETERMINATE) == (
        '\x1b]9;4;3;0\x1b\\'
    )
    # The state values are the protocol numbers themselves.
    assert TaskbarProgressState.ERROR.value == 2
    assert TaskbarProgressState.WARNING.value == 4


@pytest.mark.parametrize(
    ('percent', 'expected'),
    [(-10, '1;0'), (0, '1;0'), (33.7, '1;33'), (100, '1;100'), (150, '1;100')],
)
def test_set_taskbar_progress_clamps_percent(
    percent: float, expected: str
) -> None:
    assert taskbar_sequences(
        set_taskbar_progress(TaskbarProgressState.NORMAL, percent),
    ) == [expected]


def test_progressbar_reports_and_clears() -> None:
    fd = io.StringIO()
    bar = progressbar.ProgressBar(
        fd=fd,
        max_value=10,
        is_terminal=True,
        taskbar_progress=True,
    )
    bar.start()
    bar.update(5, force=True)
    bar.finish()

    # 0% from start(), 50% from the update, 100% from finish()'s final
    # render, then the indicator is cleared.
    assert taskbar_sequences(fd.getvalue()) == [
        '1;0',
        '1;50',
        '1;100',
        '0;0',
    ]


def test_progressbar_unknown_length_is_indeterminate() -> None:
    fd = io.StringIO()
    bar = progressbar.ProgressBar(
        fd=fd,
        max_value=progressbar.UnknownLength,
        is_terminal=True,
        taskbar_progress=True,
    )
    bar.start()
    bar.update(5, force=True)
    sequences = taskbar_sequences(fd.getvalue())
    bar.finish()

    assert sequences == ['3;0', '3;0']
    assert taskbar_sequences(fd.getvalue())[-1] == '0;0'


def test_progressbar_dirty_finish_still_clears() -> None:
    fd = io.StringIO()
    bar = progressbar.ProgressBar(
        fd=fd,
        max_value=10,
        is_terminal=True,
        taskbar_progress=True,
    )
    bar.start()
    bar.update(3, force=True)
    bar.finish(dirty=True)

    sequences = taskbar_sequences(fd.getvalue())
    # No 100% render for a dirty finish, but the indicator still goes.
    assert sequences == ['1;0', '1;30', '0;0']


def test_progressbar_disabled_by_default_without_a_terminal() -> None:
    fd = io.StringIO()
    bar = progressbar.ProgressBar(fd=fd, max_value=10)
    assert bar.taskbar_progress is False
    bar.start()
    bar.update(5, force=True)
    bar.finish()

    assert taskbar_sequences(fd.getvalue()) == []


def test_progressbar_does_not_affect_the_rendered_line() -> None:
    lines: list[str] = []
    for taskbar_progress in (False, True):
        fd = io.StringIO()
        bar = progressbar.ProgressBar(
            fd=fd,
            max_value=10,
            is_terminal=True,
            taskbar_progress=taskbar_progress,
        )
        bar.start()
        bar.update(5, force=True)
        bar.finish()
        lines.append(SEQUENCE_RE.sub('', fd.getvalue()))

    assert lines[0] == lines[1]


@pytest.mark.parametrize(
    ('value', 'expected'),
    [('1', True), ('true', True), ('0', False), ('off', False)],
)
def test_env_flag_overrides_detection(
    monkeypatch: pytest.MonkeyPatch, value: str, expected: bool
) -> None:
    monkeypatch.setenv('PROGRESSBAR_TASKBAR_PROGRESS', value)
    bar = progressbar.ProgressBar(fd=io.StringIO(), max_value=10)
    assert bar.taskbar_progress is expected

    multibar = progressbar.MultiBar(fd=io.StringIO())
    assert multibar.taskbar_progress is expected


def test_explicit_argument_beats_the_env_flag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv('PROGRESSBAR_TASKBAR_PROGRESS', '1')
    bar = progressbar.ProgressBar(
        fd=io.StringIO(),
        max_value=10,
        taskbar_progress=False,
    )
    assert bar.taskbar_progress is False

    multibar = progressbar.MultiBar(
        fd=io.StringIO(),
        taskbar_progress=False,
    )
    assert multibar.taskbar_progress is False


def make_multibar(fd: io.StringIO) -> progressbar.MultiBar:
    return progressbar.MultiBar(fd=fd, taskbar_progress=True)


def test_multibar_averages_its_bars() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    # Deliberately mismatched maximums: averaging the percentages keeps
    # the big bar from deciding the indicator on its own.
    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar['b'] = progressbar.ProgressBar(max_value=1000)
    multibar['a'].start()
    multibar['b'].start()

    multibar['a'].update(5)
    multibar['b'].update(100)
    multibar.render()
    assert taskbar_sequences(fd.getvalue()) == ['1;30']

    multibar['a'].finish()
    multibar['b'].finish()
    multibar.render()
    assert taskbar_sequences(fd.getvalue()) == ['1;30', '0;0']


def test_multibar_repeats_nothing() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar['a'].start()
    multibar['a'].update(5)

    multibar.render()
    multibar.render()
    multibar.render(force=True)

    assert taskbar_sequences(fd.getvalue()) == ['1;50']


def test_multibar_without_bars_clears() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    multibar.render()
    assert taskbar_sequences(fd.getvalue()) == ['0;0']


def test_multibar_unknown_length_is_indeterminate() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar['b'] = progressbar.ProgressBar(
        max_value=progressbar.UnknownLength,
    )
    multibar['a'].start()
    multibar['b'].start()
    multibar['a'].update(5)

    multibar.render()
    assert taskbar_sequences(fd.getvalue()) == ['3;0']


def test_multibar_unstarted_bar_is_indeterminate() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar.render()

    assert taskbar_sequences(fd.getvalue()) == ['3;0']


def test_multibar_disables_it_on_its_bars() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    bar = progressbar.ProgressBar(
        max_value=10,
        is_terminal=True,
        taskbar_progress=True,
    )
    multibar['a'] = bar

    assert bar.taskbar_progress is False

    bar.start()
    bar.update(5, force=True)
    # Only the multibar's own aggregate sequence is written.
    assert taskbar_sequences(fd.getvalue()) == []


def test_multibar_stop_clears_unfinished_bars() -> None:
    fd = io.StringIO()
    multibar = make_multibar(fd)
    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar['a'].start()
    multibar['a'].update(5)
    multibar.render()
    assert taskbar_sequences(fd.getvalue()) == ['1;50']

    multibar.stop()
    assert taskbar_sequences(fd.getvalue()) == ['1;50', '0;0']


def test_multibar_disabled_by_default_without_a_terminal() -> None:
    fd = io.StringIO()
    multibar = progressbar.MultiBar(fd=fd)
    assert multibar.taskbar_progress is False

    multibar['a'] = progressbar.ProgressBar(max_value=10)
    multibar['a'].start()
    multibar['a'].update(5)
    multibar.render()
    multibar.stop()

    assert taskbar_sequences(fd.getvalue()) == []
