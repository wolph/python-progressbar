"""Verify the command-line transfer's final progress output."""

import subprocess
import sys

import pytest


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
