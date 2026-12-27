"""Verify the command-line transfer's final progress output."""

import io
import os
import pathlib
import subprocess
import sys
import types
import typing

import pytest

import progressbar
import progressbar.__main__ as cli


@pytest.mark.parametrize('arguments', [[], ['--size', '100']])
def test_small_copy_reports_actual_byte_count(
    tmp_path, monkeypatch, arguments
):
    monkeypatch.setenv('PROGRESSBAR_MINIMUM_UPDATE_INTERVAL', '60')
    input_file = tmp_path / 'input'
    input_file.write_bytes(b'hello')
    result = subprocess.run(
        [
            sys.executable,
            '-m',
            'progressbar',
            '--bytes',
            '--numeric',
            *arguments,
            str(input_file),
        ],
        capture_output=True,
        check=True,
    )

    assert result.stdout == b'hello'
    assert result.stderr.splitlines()[-1].strip() == b'5.0 B'


def test_drawn_final_count_is_not_repeated(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A final count that the last update drew is printed once.

    The rate limit sleeps after every byte, which moves the frozen clock
    of the test suite past the update interval. The update of the last
    byte is therefore drawn, and nothing is left for the final update to
    add.

    Args:
        tmp_path: Directory for the input and the output file.
        monkeypatch: Puts a bar that writes to a buffer in the place of
            `progressbar.ProgressBar`.
    """
    drawn: io.StringIO = io.StringIO()

    class BufferedBar(progressbar.ProgressBar):
        """A bar that draws into `drawn`."""

        def __init__(self, **kwargs: typing.Any) -> None:
            """Create the bar with `drawn` as its stream.

            Args:
                **kwargs: Passed on to `progressbar.ProgressBar`.
            """
            super().__init__(fd=drawn, **kwargs)

    monkeypatch.setattr(cli.progressbar, 'ProgressBar', BufferedBar)
    input_file: pathlib.Path = tmp_path / 'input'
    input_file.write_bytes(b'abc')
    cli.main(
        [
            '--bytes',
            '--numeric',
            '--buffer-size',
            '1',
            '--rate-limit',
            '1',
            str(input_file),
            '-o',
            str(tmp_path / 'output'),
        ],
    )

    lines: list[str] = [line.strip() for line in drawn.getvalue().splitlines()]
    assert lines[-1] == '3.0 B'
    assert lines.count('3.0 B') == 1


def run_with_stderr_reader_gone(code: str) -> tuple[bytes, int]:
    """Run `code` and close its stderr once the bar has drawn a line.

    Args:
        code: The program, which reads the bytes to copy from stdin.

    Returns:
        What the program wrote to stdout and its exit status.
    """
    with subprocess.Popen(
        [sys.executable, '-c', code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as process:
        assert process.stdin and process.stdout and process.stderr
        process.stderr.readline()
        process.stderr.close()
        process.stdin.write(b'hello')
        process.stdin.close()
        output: bytes = process.stdout.read()
        return output, process.wait()


def test_complete_copy_survives_a_closed_stderr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A complete copy exits 0 and leaves stdout to the caller.

    Args:
        monkeypatch: Keeps the updates before the final one from drawing.
    """
    monkeypatch.setenv('PROGRESSBAR_MINIMUM_UPDATE_INTERVAL', '60')
    code: str = (
        'from progressbar.__main__ import main\n'
        'main([])\n'
        "print('|after', flush=True)\n"
    )
    output, status = run_with_stderr_reader_gone(code)
    assert output.split() == [b'hello|after']
    assert status == 0


@pytest.mark.skipif(
    os.name == 'nt', reason='Windows cannot tell one pipe from another'
)
def test_final_count_is_not_added_to_the_data(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Data and bar on one pipe end with the data, as in 4.7.1.

    Args:
        tmp_path: Directory for the input file.
        monkeypatch: Keeps the updates before the final one from drawing.
    """
    monkeypatch.setenv('PROGRESSBAR_MINIMUM_UPDATE_INTERVAL', '60')
    input_file: pathlib.Path = tmp_path / 'input'
    input_file.write_bytes(b'hello')
    result: subprocess.CompletedProcess[bytes] = subprocess.run(
        [sys.executable, '-m', 'progressbar', '-b', '-n', str(input_file)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=True,
    )
    assert result.stdout.endswith(b'hello')


@pytest.mark.parametrize('error', [OSError(28, 'full'), ValueError('closed')])
def test_failing_final_draw_does_not_fail_the_copy(
    error: Exception,
) -> None:
    """A display that fails on the final draw is ignored.

    Args:
        error: What the draw raises.
    """

    class FailingBar:
        """A bar whose draw fails."""

        _last_drawn_value: int = 0
        fd: typing.IO[str]

        def update(self, value: int, force: bool) -> None:
            """Raise the error of this case.

            Args:
                value: The amount to draw.
                force: Whether to skip the redraw gate.
            """
            raise error

    bar: typing.Any = FailingBar()
    bar.fd = io.StringIO()
    cli._draw_final_count(bar, 5, io.BytesIO())

    read_end, write_end = os.pipe()
    with os.fdopen(read_end, 'rb') as reader:
        with os.fdopen(write_end, 'w') as display:
            bar.fd = display
            display.write('spam')
            cli._draw_final_count(bar, 5, io.BytesIO())
            display.write('eggs')
        assert reader.read() == b'eggs'


@pytest.mark.parametrize(
    ('stderr_is_terminal', 'expected'), [(True, True), (False, False)]
)
def test_data_in_a_pipe_may_reach_the_terminal(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    stderr_is_terminal: bool,
    expected: bool,
) -> None:
    """Piped data only shares the display when stderr is a terminal.

    Args:
        tmp_path: Directory for the file that stands in for stderr.
        monkeypatch: Makes the stand-in answer.
        stderr_is_terminal: What the stand-in says it is.
        expected: Whether the data may be on the same display.
    """
    read_end, write_end = os.pipe()
    with (
        os.fdopen(read_end, 'rb'),
        os.fdopen(write_end, 'wb') as data,
        (tmp_path / 'stderr').open('w') as display,
    ):
        monkeypatch.setattr(display, 'isatty', lambda: stderr_is_terminal)
        assert cli._may_share_display(display, data) is expected


@pytest.mark.parametrize('descriptor', [-1, None])
def test_stderr_without_a_usable_descriptor(
    monkeypatch: pytest.MonkeyPatch,
    descriptor: typing.Any,
) -> None:
    """A stand-in stderr with a made-up descriptor is not an error.

    Args:
        monkeypatch: Gives the stand-in its descriptor.
        descriptor: What its `fileno()` returns.
    """
    display: io.StringIO = io.StringIO()
    monkeypatch.setattr(display, 'fileno', lambda: descriptor)
    assert cli._may_share_display(display, io.BytesIO()) is False


def test_unnumbered_streams_are_not_the_same_pipe(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two pipes that are both numbered 0, as on Windows, are apart.

    Args:
        monkeypatch: Makes `os.fstat` answer as it does on Windows.
    """
    pipe: os.stat_result = os.stat_result((0o010600, *[0] * 9))
    display: io.StringIO = io.StringIO()
    data: io.BytesIO = io.BytesIO()
    for stream in (display, data):
        monkeypatch.setattr(stream, 'fileno', lambda: 0)
    monkeypatch.setattr(cli.os, 'fstat', lambda descriptor: pipe)
    assert cli._may_share_display(display, data) is False


def test_stderr_without_isatty(tmp_path: pathlib.Path) -> None:
    """A stream that only has a descriptor is not taken for a terminal.

    Args:
        tmp_path: Directory for the file behind the descriptor.
    """
    with (tmp_path / 'stderr').open('w') as display:
        stream: typing.Any = types.SimpleNamespace(fileno=display.fileno)
        with (tmp_path / 'output').open('wb') as output:
            assert cli._may_share_display(stream, output) is False


def test_data_and_bar_in_one_file_share_the_display(
    tmp_path: pathlib.Path,
) -> None:
    """Two streams on one file are recognised as the same display.

    Args:
        tmp_path: Directory for the file.
    """
    with (
        (tmp_path / 'both').open('w') as display,
        (tmp_path / 'both').open('ab') as data,
    ):
        assert cli._may_share_display(display, data) is True


def test_amount_at_the_declared_size_is_not_repeated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A bar that `--size` keeps at its starting line gets no second one.

    Args:
        monkeypatch: Keeps the updates before the final one from drawing.
    """
    monkeypatch.setenv('PROGRESSBAR_MINIMUM_UPDATE_INTERVAL', '60')
    result: subprocess.CompletedProcess[bytes] = subprocess.run(
        [sys.executable, '-m', 'progressbar', '-b', '-n', '--size', '0'],
        input=b'hello',
        capture_output=True,
        check=True,
    )
    assert result.stderr.split() == [b'0.0', b'B']
