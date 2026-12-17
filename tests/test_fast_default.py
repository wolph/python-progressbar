from __future__ import annotations

import gc
import io
import re
import sys

import pytest

import progressbar

# Alias (not a `from` import) so CodeQL doesn't flag `progressbar` as imported
# with both `import` and `import from`.
fast_module = progressbar.fast

#: The `OSC 9;4` taskbar progress sequence a bar writes to a terminal. It
#: is zero-width and carries no text, so it is dropped before the repaints
#: below are measured. Its own behaviour is covered by
#: tests/test_taskbar_progress.py.
TASKBAR_RE: re.Pattern[str] = re.compile(r'\x1b\]9;4;\d+;\d+\x1b\\')


class TTY(io.StringIO):
    def isatty(self) -> bool:
        return True

    def repaints(self) -> list[str]:
        value = TASKBAR_RE.sub('', self.getvalue())
        return [p for p in value.split('\r') if p]


def test_fast_known_length_renders_and_completes():
    fd = TTY()
    bar = fast_module.FastProgressBar(max_value=1000, fd=fd)
    out = list(bar(range(1000)))
    assert out == list(range(1000))
    assert bar.value == 1000
    assert bar.percentage == 100.0
    assert bar._finished
    frames = fd.repaints()
    assert frames, 'fast bar drew nothing'
    # Close-to-default look: percentage, (n of max), a bar, Elapsed/ETA.
    last = frames[-1]
    assert '100%' in last
    assert '(1000 of 1000)' in last
    assert '|' in last  # bar delimiters
    assert 'Elapsed Time:' in last


def test_fast_elapsed_with_no_start_time():
    """Test _fast_elapsed returns 0 when start_time is None."""
    fd = TTY()
    bar = fast_module.FastProgressBar(max_value=100, fd=fd)
    assert bar._fast_elapsed() == 0.0


def test_fast_format_line_with_eta_calculation():
    """Test ETA calculation path with done > 0 and elapsed > 0."""
    from datetime import datetime, timedelta

    fd = TTY()
    bar = fast_module.FastProgressBar(max_value=100, fd=fd)
    # Manually set start_time to the past to ensure elapsed > 0
    bar.start_time = datetime.now() - timedelta(seconds=2)
    bar.value = 50  # Set done=50 to enable ETA calculation
    line = bar._format_line()
    # With done > 0 and elapsed > 0, ETA is computed instead of '--:--:--'.
    assert 'ETA:' in line
    assert 'ETA: --:--:--' not in line


def test_fast_spinner_frames_cycle():
    """The spinner is exactly four frames and cycles through all of them.

    Regression: the raw literal ``r'|/-\\'`` is 5 chars long (the escape is not
    collapsed), so the intended four-frame cycle was fragile and length-coupled
    to a hardcoded ``% 4``.
    """
    from datetime import datetime, timedelta

    assert len(fast_module._SPINNER_FRAMES) == 4
    assert set(fast_module._SPINNER_FRAMES) == set('|/-\\')

    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=progressbar.UnknownLength, fd=fd
    )
    bar.start_time = datetime(2020, 1, 1)
    seen = []
    for quarter in range(4):
        # Freeze elapsed at exact quarter-seconds so int(elapsed * 4) walks
        # 0, 1, 2, 3 and must surface each distinct frame.
        bar.end_time = bar.start_time + timedelta(seconds=quarter / 4)
        seen.append(bar._format_line().lstrip()[0])

    assert seen == ['|', '/', '-', '\\']


def test_fast_format_line_uses_native_hook(monkeypatch):
    """The native `_format_fast_line` hook takes precedence when set."""

    def stub(bar) -> str:
        return 'NATIVE_HOOK_OUTPUT'

    monkeypatch.setattr(fast_module, '_format_fast_line', stub)
    fd = TTY()
    bar = fast_module.FastProgressBar(max_value=100, fd=fd)
    assert bar._format_line() == 'NATIVE_HOOK_OUTPUT'


def test_fast_unknown_length_renders_count_and_elapsed():
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=progressbar.UnknownLength, fd=fd
    )
    out = list(bar(iter(range(40))))
    assert out == list(range(40))
    assert bar.value == 39
    last = fd.repaints()[-1]
    assert 'Elapsed Time:' in last
    assert '40' in last  # the count is shown
    assert ' of ' not in last  # no "(n of max)" when length unknown


def test_fast_prefix_suffix_in_line_not_widgets():
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=10, fd=fd, prefix='load ', suffix=' done'
    )
    list(bar(range(10)))
    assert bar.widgets == []  # prefix/suffix not injected as widgets
    last = fd.repaints()[-1]
    assert last.lstrip().startswith('load')
    assert 'done' in last


def test_fast_empty_iterable():
    fd = TTY()
    bar = fast_module.FastProgressBar(max_value=0, fd=fd)
    assert list(bar([])) == []
    assert bar._finished


def test_fast_break_restores_streams():
    real_out = sys.stdout
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=1000, fd=fd, redirect_stdout=True
    )
    for i in bar(range(1000)):
        if i == 5:
            break
    del bar
    gc.collect()
    assert sys.stdout is real_out


def test_fast_with_statement():
    fd = TTY()
    with fast_module.FastProgressBar(max_value=10, fd=fd) as bar:
        out = list(bar(range(10)))
    assert out == list(range(10))
    assert bar._finished


def test_shortcut_dispatch(monkeypatch):
    # Record which class the shortcut constructs for each input combination.
    from progressbar import shortcuts

    calls = {'fast': 0, 'full': 0}

    class FastSpy(fast_module.FastProgressBar):
        def __init__(self, *a, **k):
            calls['fast'] += 1
            super().__init__(*a, **k)

    class FullSpy(progressbar.ProgressBar):
        def __init__(self, *a, **k):
            calls['full'] += 1
            super().__init__(*a, **k)

    monkeypatch.setattr(shortcuts.fast_module, 'FastProgressBar', FastSpy)
    monkeypatch.setattr(shortcuts.bar, 'ProgressBar', FullSpy)

    # Default (no widgets, no fast flag) -> fast.
    assert list(shortcuts.progressbar(range(3), fd=TTY())) == [0, 1, 2]
    assert calls == {'fast': 1, 'full': 0}

    # Custom widgets -> full.
    list(
        shortcuts.progressbar(
            range(3), fd=TTY(), widgets=[progressbar.Percentage()]
        )
    )
    assert calls == {'fast': 1, 'full': 1}

    # fast=False -> full even with no widgets.
    list(shortcuts.progressbar(range(3), fd=TTY(), fast=False))
    assert calls == {'fast': 1, 'full': 2}

    # Env override forces full.
    monkeypatch.setenv('PROGRESSBAR_DISABLE_FASTPATH', '1')
    list(shortcuts.progressbar(range(3), fd=TTY()))
    assert calls == {'fast': 1, 'full': 3}

    # Dynamic variables force full (the fast formatter can't render them).
    monkeypatch.delenv('PROGRESSBAR_DISABLE_FASTPATH', raising=False)
    list(shortcuts.progressbar(range(3), fd=TTY(), variables={'x': 1}))
    assert calls == {'fast': 1, 'full': 4}


def test_full_bar_injects_prefix_suffix_widgets():
    # The full ProgressBar (unlike the fast bar) injects prefix/suffix as
    # FormatLabel widgets in start(); exercise that path directly.
    fd = TTY()
    bar_ = progressbar.ProgressBar(
        max_value=10, fd=fd, prefix='pre ', suffix=' suf'
    )
    list(bar_(range(10)))
    assert bar_.widgets  # widgets were built (not the fast empty list)
    last = fd.repaints()[-1]
    assert 'pre' in last
    assert 'suf' in last


def test_import_progressbar_is_lazy():
    # A fresh interpreter: `import progressbar` must not eagerly pull heavy
    # submodules; FastProgressBar still resolves lazily.
    import subprocess

    check = (
        'import sys, progressbar\n'
        'assert "progressbar.multi" not in sys.modules\n'
        'assert progressbar.FastProgressBar is not None\n'
        'print("ok")\n'
    )
    out = subprocess.run(
        [sys.executable, '-c', check], capture_output=True, text=True
    )
    assert out.returncode == 0, out.stderr
    assert 'ok' in out.stdout


def test_fast_path_does_not_import_widgets_or_colors():
    # Running the fast default end-to-end must not pull in the widgets module
    # or the terminal colour tables (the heaviest imports).
    import subprocess

    check = (
        'import sys, progressbar\n'
        'list(progressbar.progressbar(range(10)))\n'
        'assert "progressbar.widgets" not in sys.modules\n'
        'assert "progressbar.terminal.colors" not in sys.modules\n'
        'print("ok")\n'
    )
    out = subprocess.run(
        [sys.executable, '-c', check], capture_output=True, text=True
    )
    assert out.returncode == 0, out.stderr
    assert 'ok' in out.stdout


@pytest.mark.parametrize('width', [80, 110])
@pytest.mark.parametrize(
    ('prefix', 'suffix'),
    [
        ('', ''),
        ('load ', ''),
        ('', ' done'),
        ('load ', ' done'),
        ('\x1b[31mload \x1b[0m', ' done'),
    ],
)
def test_fast_labels_share_terminal_width(width, prefix, suffix):
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=10, fd=fd, term_width=width, prefix=prefix, suffix=suffix
    )
    assert list(bar(range(10))) == list(range(10))
    for frame in fd.repaints():
        assert progressbar.utils.len_color(frame.rstrip('\r\n')) == width


def test_fast_labels_use_custom_width_measurement():
    def display_width(text):
        return progressbar.utils.len_color(text.replace('界', 'xx'))

    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=10,
        fd=fd,
        term_width=80,
        prefix='界 ',
        suffix=' 界',
        custom_len=display_width,
    )
    assert list(bar(range(10))) == list(range(10))
    for frame in fd.repaints():
        assert display_width(frame.rstrip('\r\n')) == 80


def test_shortcut_desc_shares_terminal_width():
    fd = TTY()
    assert list(
        progressbar.progressbar(range(10), fd=fd, desc='load ', term_width=80)
    ) == list(range(10))
    for frame in fd.repaints():
        assert progressbar.utils.len_color(frame.rstrip('\r\n')) == 80


@pytest.mark.parametrize(
    ('label', 'rendered'),
    [(1, '1'), (b'x ', 'b\x27x \x27'), (True, 'True')],
)
def test_fast_non_str_labels_still_render(label, rendered):
    # 4.6.0 rendered labels through an f-string, so non-str values printed.
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=3, fd=fd, term_width=80, prefix=label, suffix=label
    )
    assert list(bar(range(3))) == [0, 1, 2]
    frame = fd.repaints()[-1].rstrip('\r\n')
    assert frame.startswith(rendered)
    assert frame.endswith(rendered)
    assert len(frame) == 80


@pytest.mark.parametrize('custom_len', [None, lambda text: float(len(text))])
def test_fast_tolerates_uncallable_or_float_custom_len(custom_len):
    # 4.6.0 never called custom_len on the fast path, so these rendered.
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=3,
        fd=fd,
        term_width=80,
        prefix='load ',
        custom_len=custom_len,
    )
    assert list(bar(range(3))) == [0, 1, 2]
    for frame in fd.repaints():
        assert len(frame.rstrip('\r\n')) == 80


def test_fast_coloured_prefix_counts_visible_width_only():
    # A label carrying escape codes is measured through len_color, so the
    # bar still fills the terminal width exactly.
    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=3,
        fd=fd,
        term_width=80,
        prefix='\x1b[31mload\x1b[39m ',
        suffix=' \x1b[1mnow\x1b[0m',
        # Keep the escapes in the output whatever the CI terminal
        # supports, the width arithmetic is what this test is about.
        enable_colors=True,
    )
    assert list(bar(range(3))) == [0, 1, 2]
    frames = fd.repaints()
    assert frames
    for frame in frames:
        assert '\x1b[31m' in frame
        assert progressbar.utils.len_color(frame.rstrip('\r\n')) == 80


def test_fast_str_subclass_labels_render_as_plain_text():
    class Label(str):
        pass

    fd = TTY()
    bar = fast_module.FastProgressBar(
        max_value=3,
        fd=fd,
        term_width=80,
        prefix=Label('load '),
        suffix=Label(' now'),
    )
    assert list(bar(range(3))) == [0, 1, 2]
    frames = fd.repaints()
    assert frames
    for frame in frames:
        assert frame.startswith(('\rload ', 'load '))
        assert frame.rstrip('\r\n').endswith(' now')
        assert len(frame.rstrip('\r\n')) == 80
