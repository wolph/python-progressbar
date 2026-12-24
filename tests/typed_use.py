"""Calls into progressbar, written the way the last release accepted them.

`ppt check-compat --typed-use tests/typed_use.py` runs mypy, pyright,
basedpyright, ty and pyrefly over this file, once against the last
release and once against the working tree. An error that only the
working tree gives is a typing break for users of the release.

Every line is written from the released signatures and the released
README, never from unreleased code, and carries no comment that switches
a type checker off. The uses sit in a test function so that the default
test run executes them as well.
"""

from __future__ import annotations

import collections
import collections.abc
import concurrent.futures
import datetime
import functools
import io
import re
import subprocess
import sys
import types
import typing

import progressbar
import progressbar.__about__
import progressbar.__main__
import progressbar._parallel
import progressbar._parallel._async
import progressbar._parallel._common
import progressbar._parallel._decorator
import progressbar._parallel._shell
import progressbar._parallel._sync
import progressbar.bar
import progressbar.base
import progressbar.env
import progressbar.fast
import progressbar.multi
import progressbar.shortcuts
import progressbar.terminal
import progressbar.terminal.colors
import progressbar.widgets


def test_readme_quick_start() -> None:
    """The quick start of the README, with its result in a typed name."""
    items: collections.abc.Iterator[int] = progressbar.progressbar(
        range(100),
        desc='Loading',
    )
    assert list(items) == list(range(100))


if typing.TYPE_CHECKING:
    terminal_clear_line: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_LINE
    )
    terminal_clear_line_all: progressbar.terminal.CSI = (
        progressbar.terminal.CLEAR_LINE_ALL
    )
    terminal_clear_line_left: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_LINE_LEFT
    )
    terminal_clear_line_right: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_LINE_RIGHT
    )
    terminal_clear_screen: progressbar.terminal.CSI = (
        progressbar.terminal.CLEAR_SCREEN
    )
    terminal_clear_screen_all: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_SCREEN_ALL
    )
    terminal_clear_screen_all_and_history: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_SCREEN_ALL_AND_HISTORY
    )
    terminal_clear_screen_till_end: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_SCREEN_TILL_END
    )
    terminal_clear_screen_till_start: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CLEAR_SCREEN_TILL_START
    )
    terminal_column: progressbar.terminal.CSI = progressbar.terminal.COLUMN
    terminal_cup: progressbar.terminal.CSI = progressbar.terminal.CUP

    class TerminalCSIOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `CSI`."""

        code: str

    class TerminalCSI(progressbar.terminal.CSI):
        """A `CSI` with the released signatures of its methods."""

        def __init__(self, code: str, *default_args: typing.Any) -> None:
            """Hand the released arguments to `CSI.__init__`."""
            super().__init__(code, *default_args)

        def __call__(self, *args: typing.Any) -> str:
            """Hand the released arguments to `CSI.__call__`."""
            return super().__call__(*args)

    terminal_csi: progressbar.terminal.CSI = progressbar.terminal.CSI(
        'H', 1, 1
    )
    terminal_csi_keyword: progressbar.terminal.CSI = progressbar.terminal.CSI(
        code='H'
    )
    terminal_csi_options: TerminalCSIOptions = {'code': 'H'}
    terminal_csi_starred: progressbar.terminal.CSI = progressbar.terminal.CSI(
        **terminal_csi_options
    )
    terminal_csi_factory: collections.abc.Callable[
        ..., progressbar.terminal.CSI
    ] = progressbar.terminal.CSI
    terminal_csi_init: collections.abc.Callable[..., None] = (
        progressbar.terminal.CSI.__init__
    )
    terminal_csi_arguments: tuple[int, ...] = (1, 2)
    terminal_csi_text: str = terminal_csi(1, 2)
    terminal_csi_default_text: str = terminal_csi()
    terminal_csi_star_text: str = terminal_csi(*terminal_csi_arguments)
    terminal_csi_call: collections.abc.Callable[..., str] = (
        progressbar.terminal.CSI.__call__
    )
    terminal_csi_bound_call: collections.abc.Callable[..., str] = terminal_csi
    terminal_csi_subclass: progressbar.terminal.CSI = TerminalCSI('H', 1, 1)

    class TerminalCSINoArg(progressbar.terminal.CSINoArg):
        """A `CSINoArg` subclass, which the release allowed."""

    terminal_csi_no_arg: progressbar.terminal.CSINoArg = (
        progressbar.terminal.CSINoArg('2K')
    )
    terminal_csi_no_arg_text: str = terminal_csi_no_arg()
    terminal_csi_no_arg_factory: collections.abc.Callable[
        [str], progressbar.terminal.CSINoArg
    ] = progressbar.terminal.CSINoArg
    terminal_csi_no_arg_subclass: progressbar.terminal.CSINoArg = (
        TerminalCSINoArg('2K')
    )

    class TerminalClearLineOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `clear_line`."""

        n: int

    terminal_clear_line_text: str = progressbar.terminal.clear_line(n=1)
    terminal_clear_line_callback: collections.abc.Callable[[int], str] = (
        progressbar.terminal.clear_line
    )
    terminal_clear_line_options: TerminalClearLineOptions = {'n': 1}
    terminal_clear_line_starred: str = progressbar.terminal.clear_line(
        **terminal_clear_line_options
    )
    terminal_clear_line_mapped: list[str] = list(
        map(progressbar.terminal.clear_line, [1, 2])
    )
    terminal_down: progressbar.terminal.CSI = progressbar.terminal.DOWN
    terminal_hide_cursor: progressbar.terminal.CSINoArg = (
        progressbar.terminal.HIDE_CURSOR
    )
    terminal_left: progressbar.terminal.CSI = progressbar.terminal.LEFT
    terminal_next_line: progressbar.terminal.CSI = (
        progressbar.terminal.NEXT_LINE
    )
    terminal_previous_line: progressbar.terminal.CSI = (
        progressbar.terminal.PREVIOUS_LINE
    )
    terminal_restore_cursor: progressbar.terminal.CSINoArg = (
        progressbar.terminal.RESTORE_CURSOR
    )
    terminal_right: progressbar.terminal.CSI = progressbar.terminal.RIGHT
    terminal_save_cursor: progressbar.terminal.CSINoArg = (
        progressbar.terminal.SAVE_CURSOR
    )
    terminal_scroll_down: progressbar.terminal.CSI = (
        progressbar.terminal.SCROLL_DOWN
    )
    terminal_scroll_up: progressbar.terminal.CSI = (
        progressbar.terminal.SCROLL_UP
    )
    terminal_show_cursor: progressbar.terminal.CSINoArg = (
        progressbar.terminal.SHOW_CURSOR
    )
    terminal_up: progressbar.terminal.CSI = progressbar.terminal.UP

    class TerminalSGR(progressbar.terminal.SGR):
        """An `SGR` subclass, which the release allowed."""

    terminal_sgr: progressbar.terminal.SGR = progressbar.terminal.SGR(1, 22)
    terminal_sgr_keyword: progressbar.terminal.SGR = progressbar.terminal.SGR(
        start_code=1,
        end_code=22,
    )
    terminal_sgr_factory: collections.abc.Callable[
        [int, int], progressbar.terminal.SGR
    ] = progressbar.terminal.SGR
    terminal_sgr_subclass: progressbar.terminal.SGR = TerminalSGR(1, 22)
    terminal_sgr_text: str = terminal_sgr('spam')
    terminal_bold: progressbar.terminal.SGR = progressbar.terminal.bold
    terminal_double_underline: progressbar.terminal.SGR = (
        progressbar.terminal.double_underline
    )
    terminal_encircled: progressbar.terminal.SGR = (
        progressbar.terminal.encircled
    )
    terminal_faint: progressbar.terminal.SGR = progressbar.terminal.faint
    terminal_fast_blink: progressbar.terminal.SGR = (
        progressbar.terminal.fast_blink
    )
    terminal_framed: progressbar.terminal.SGR = progressbar.terminal.framed
    terminal_gothic: progressbar.terminal.SGR = progressbar.terminal.gothic
    terminal_inverse: progressbar.terminal.SGR = progressbar.terminal.inverse
    terminal_italic: progressbar.terminal.SGR = progressbar.terminal.italic
    terminal_overline: progressbar.terminal.SGR = progressbar.terminal.overline
    terminal_slow_blink: progressbar.terminal.SGR = (
        progressbar.terminal.slow_blink
    )
    terminal_strike_through: progressbar.terminal.SGR = (
        progressbar.terminal.strike_through
    )
    terminal_underline: progressbar.terminal.SGR = (
        progressbar.terminal.underline
    )

    class TerminalColorOptions(typing.TypedDict, total=False):
        """The released fields of `Color`."""

        rgb: progressbar.terminal.RGB
        hls: progressbar.terminal.HSL
        name: str | None
        xterm: int | None

    class TerminalColorCallOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `Color.__call__`."""

        value: str

    class TerminalColorInterpolateOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `Color.interpolate`."""

        end: progressbar.terminal.Color
        step: float

    class TerminalColor(progressbar.terminal.Color):
        """A `Color` with the released signatures of its members."""

        def __call__(self, value: str) -> str:
            """Hand the released argument to `Color.__call__`."""
            return super().__call__(value)

        def __repr__(self) -> str:
            """Return what `Color.__repr__` returns."""
            return super().__repr__()

        def interpolate(
            self,
            end: progressbar.terminal.Color,
            step: float,
        ) -> progressbar.terminal.Color:
            """Hand the released arguments to `Color.interpolate`."""
            return super().interpolate(end, step)

        @property
        def ansi(self) -> str | None:
            """Return what `Color.ansi` returns."""
            return super().ansi

        @property
        def bg(
            self,
        ) -> progressbar.terminal.DummyColor | progressbar.terminal.SGRColor:
            """Return what `Color.bg` returns."""
            return super().bg

        @property
        def fg(
            self,
        ) -> progressbar.terminal.SGRColor | progressbar.terminal.WindowsColor:
            """Return what `Color.fg` returns."""
            return super().fg

        @property
        def underline(
            self,
        ) -> progressbar.terminal.DummyColor | progressbar.terminal.SGRColor:
            """Return what `Color.underline` returns."""
            return super().underline

    terminal_rgb: progressbar.terminal.RGB = progressbar.terminal.RGB(
        red=0,
        green=255,
        blue=255,
    )
    terminal_hsl: progressbar.terminal.HSL = progressbar.terminal.HSL(
        hue=180,
        saturation=100,
        lightness=50,
    )
    terminal_color: progressbar.terminal.Color = progressbar.terminal.Color(
        rgb=terminal_rgb,
        hls=terminal_hsl,
        name='Aqua',
        xterm=14,
    )
    terminal_color_unnamed: progressbar.terminal.Color = (
        progressbar.terminal.Color(
            terminal_rgb,
            terminal_hsl,
            None,
            None,
        )
    )
    terminal_color_options: TerminalColorOptions = {
        'rgb': terminal_rgb,
        'hls': terminal_hsl,
        'name': None,
        'xterm': None,
    }
    terminal_color_starred: progressbar.terminal.Color = (
        progressbar.terminal.Color(**terminal_color_options)
    )
    terminal_color_factory: collections.abc.Callable[
        [
            progressbar.terminal.RGB,
            progressbar.terminal.HSL,
            str | None,
            int | None,
        ],
        progressbar.terminal.Color,
    ] = progressbar.terminal.Color
    terminal_color_subclass: progressbar.terminal.Color = TerminalColor(
        terminal_rgb,
        terminal_hsl,
        None,
        None,
    )
    terminal_color_text: str = terminal_color(value='spam')
    terminal_color_call_options: TerminalColorCallOptions = {'value': 'spam'}
    terminal_color_text_starred: str = terminal_color(
        **terminal_color_call_options
    )
    terminal_color_call: collections.abc.Callable[
        [progressbar.terminal.Color, str], str
    ] = progressbar.terminal.Color.__call__
    terminal_color_bound_call: collections.abc.Callable[[str], str] = (
        terminal_color.__call__
    )
    terminal_color_texts: list[str] = list(
        map(terminal_color.__call__, ['spam'])
    )
    terminal_color_repr: str = repr(terminal_color)
    terminal_color_repr_direct: str = terminal_color.__repr__()
    terminal_color_repr_callback: collections.abc.Callable[[], str] = (
        terminal_color.__repr__
    )
    terminal_color_repr_unbound: collections.abc.Callable[
        [progressbar.terminal.Color], str
    ] = progressbar.terminal.Color.__repr__
    terminal_color_between: progressbar.terminal.Color = (
        terminal_color.interpolate(end=terminal_color_unnamed, step=0.5)
    )
    terminal_color_interpolate_options: TerminalColorInterpolateOptions = {
        'end': terminal_color_unnamed,
        'step': 0.5,
    }
    terminal_color_between_starred: progressbar.terminal.Color = (
        terminal_color.interpolate(**terminal_color_interpolate_options)
    )
    terminal_color_interpolate: collections.abc.Callable[
        [progressbar.terminal.Color, float], progressbar.terminal.Color
    ] = terminal_color.interpolate
    terminal_color_interpolate_unbound: collections.abc.Callable[
        [progressbar.terminal.Color, progressbar.terminal.Color, float],
        progressbar.terminal.Color,
    ] = progressbar.terminal.Color.interpolate
    terminal_color_ansi: str | None = terminal_color.ansi
    terminal_color_bg: (
        progressbar.terminal.DummyColor | progressbar.terminal.SGRColor
    ) = terminal_color.bg
    terminal_color_fg: (
        progressbar.terminal.SGRColor | progressbar.terminal.WindowsColor
    ) = terminal_color.fg
    terminal_color_underline: (
        progressbar.terminal.DummyColor | progressbar.terminal.SGRColor
    ) = terminal_color.underline
    terminal_color_fg_text: str = terminal_color.fg('spam')
    terminal_color_bg_text: str = terminal_color.bg('spam')
    terminal_color_underline_text: str = terminal_color.underline('spam')

    class TerminalWindowsColorOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `WindowsColor`."""

        color: progressbar.terminal.Color

    class TerminalWindowsColor(progressbar.terminal.WindowsColor):
        """A `WindowsColor` with the released signature of `__init__`."""

        def __init__(self, color: progressbar.terminal.Color) -> None:
            """Hand the released argument to `WindowsColor.__init__`."""
            super().__init__(color)

    terminal_windows_color: progressbar.terminal.WindowsColor = (
        progressbar.terminal.WindowsColor(color=terminal_color)
    )
    terminal_windows_color_options: TerminalWindowsColorOptions = {
        'color': terminal_color,
    }
    terminal_windows_color_starred: progressbar.terminal.WindowsColor = (
        progressbar.terminal.WindowsColor(**terminal_windows_color_options)
    )
    terminal_windows_color_factory: collections.abc.Callable[
        [progressbar.terminal.Color], progressbar.terminal.WindowsColor
    ] = progressbar.terminal.WindowsColor
    terminal_windows_color_init: collections.abc.Callable[..., None] = (
        progressbar.terminal.WindowsColor.__init__
    )
    terminal_windows_color_subclass: progressbar.terminal.WindowsColor = (
        TerminalWindowsColor(terminal_color)
    )
    terminal_windows_color_text: str = terminal_windows_color('spam')

    class TerminalSGRColorOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `SGRColor`."""

        color: progressbar.terminal.Color
        start_code: int
        end_code: int

    class TerminalSGRColorCallOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `SGRColor.__call__`."""

        text: str

    class TerminalSGRColor(progressbar.terminal.SGRColor):
        """An `SGRColor` with the released signatures of its methods."""

        def __init__(
            self,
            color: progressbar.terminal.Color,
            start_code: int,
            end_code: int,
        ) -> None:
            """Hand the released arguments to `SGRColor.__init__`."""
            super().__init__(color, start_code, end_code)

        def __call__(self, text: str, *args: typing.Any) -> str:
            """Hand the released arguments to `SGRColor.__call__`."""
            return super().__call__(text, *args)

    terminal_sgr_color: progressbar.terminal.SGRColor = (
        progressbar.terminal.SGRColor(
            color=terminal_color,
            start_code=38,
            end_code=39,
        )
    )
    terminal_sgr_color_options: TerminalSGRColorOptions = {
        'color': terminal_color,
        'start_code': 38,
        'end_code': 39,
    }
    terminal_sgr_color_starred: progressbar.terminal.SGRColor = (
        progressbar.terminal.SGRColor(**terminal_sgr_color_options)
    )
    terminal_sgr_color_factory: collections.abc.Callable[
        [progressbar.terminal.Color, int, int],
        progressbar.terminal.SGRColor,
    ] = progressbar.terminal.SGRColor
    terminal_sgr_color_init: collections.abc.Callable[..., None] = (
        progressbar.terminal.SGRColor.__init__
    )
    terminal_sgr_color_subclass: progressbar.terminal.SGRColor = (
        TerminalSGRColor(terminal_color, 38, 39)
    )
    terminal_sgr_color_text: str = terminal_sgr_color(text='spam')
    terminal_sgr_color_call_options: TerminalSGRColorCallOptions = {
        'text': 'spam',
    }
    terminal_sgr_color_text_starred: str = terminal_sgr_color(
        **terminal_sgr_color_call_options
    )
    terminal_sgr_color_text_arguments: str = terminal_sgr_color(
        'spam',
        *terminal_csi_arguments,
    )
    terminal_sgr_color_call: collections.abc.Callable[..., str] = (
        progressbar.terminal.SGRColor.__call__
    )
    terminal_sgr_color_bound_call: collections.abc.Callable[[str], str] = (
        terminal_sgr_color
    )
    terminal_sgr_color_texts: list[str] = list(
        map(terminal_sgr_color, ['spam'])
    )

    class TerminalValueOptions(typing.TypedDict, total=False):
        """The released keyword parameter of the `get_color` methods."""

        value: float

    class TerminalColorBase(progressbar.terminal.ColorBase):
        """A `ColorBase` with the released signature of `get_color`."""

        def get_color(self, value: float) -> progressbar.terminal.Color:
            """Hand the released argument to `ColorBase.get_color`."""
            return super().get_color(value)

    terminal_value_options: TerminalValueOptions = {'value': 0.5}
    terminal_color_base: progressbar.terminal.ColorBase = TerminalColorBase()
    terminal_color_base_class: type[progressbar.terminal.ColorBase] = (
        progressbar.terminal.ColorBase
    )
    terminal_color_base_color: progressbar.terminal.Color = (
        terminal_color_base.get_color(value=0.5)
    )
    terminal_color_base_color_starred: progressbar.terminal.Color = (
        terminal_color_base.get_color(**terminal_value_options)
    )
    terminal_color_base_get_color: collections.abc.Callable[
        [float], progressbar.terminal.Color
    ] = terminal_color_base.get_color
    terminal_color_base_get_color_unbound: collections.abc.Callable[
        [progressbar.terminal.ColorBase, float], progressbar.terminal.Color
    ] = progressbar.terminal.ColorBase.get_color

    class TerminalColorGradientOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `ColorGradient`."""

        interpolate: (
            collections.abc.Callable[
                [
                    progressbar.terminal.Color,
                    progressbar.terminal.Color,
                    float,
                ],
                progressbar.terminal.Color,
            ]
            | None
        )

    class TerminalColorGradient(progressbar.terminal.ColorGradient):
        """A `ColorGradient` with the released signatures of its members."""

        _terminal_colors: tuple[progressbar.terminal.Color, ...]
        _terminal_interpolate: (
            collections.abc.Callable[
                [
                    progressbar.terminal.Color,
                    progressbar.terminal.Color,
                    float,
                ],
                progressbar.terminal.Color,
            ]
            | None
        )

        def __init__(
            self,
            *colors: progressbar.terminal.Color,
            interpolate: (
                collections.abc.Callable[
                    [
                        progressbar.terminal.Color,
                        progressbar.terminal.Color,
                        float,
                    ],
                    progressbar.terminal.Color,
                ]
                | None
            ) = progressbar.terminal.Colors.interpolate,
        ) -> None:
            """Hand the released arguments to `ColorGradient.__init__`."""
            super().__init__(*colors, interpolate=interpolate)

        def __call__(self, value: float) -> progressbar.terminal.Color:
            """Hand the released argument to `ColorGradient.__call__`."""
            return super().__call__(value)

        def get_color(self, value: float) -> progressbar.terminal.Color:
            """Hand the released argument to `ColorGradient.get_color`."""
            return super().get_color(value)

        @property
        def colors(self) -> tuple[progressbar.terminal.Color, ...]:
            """Return the colours, typed as the release typed them."""
            return self._terminal_colors

        @colors.setter
        def colors(
            self,
            colors: tuple[progressbar.terminal.Color, ...],
        ) -> None:
            self._terminal_colors = colors

        @property
        def interpolate(
            self,
        ) -> (
            collections.abc.Callable[
                [
                    progressbar.terminal.Color,
                    progressbar.terminal.Color,
                    float,
                ],
                progressbar.terminal.Color,
            ]
            | None
        ):
            """Return the blend function, typed as the release typed it."""
            return self._terminal_interpolate

        @interpolate.setter
        def interpolate(
            self,
            interpolate: (
                collections.abc.Callable[
                    [
                        progressbar.terminal.Color,
                        progressbar.terminal.Color,
                        float,
                    ],
                    progressbar.terminal.Color,
                ]
                | None
            ),
        ) -> None:
            self._terminal_interpolate = interpolate

    terminal_gradient: progressbar.terminal.ColorGradient = (
        progressbar.terminal.ColorGradient(
            terminal_color,
            terminal_color_unnamed,
        )
    )
    terminal_gradient_stepped: progressbar.terminal.ColorGradient = (
        progressbar.terminal.ColorGradient(terminal_color, interpolate=None)
    )
    terminal_gradient_blended: progressbar.terminal.ColorGradient = (
        progressbar.terminal.ColorGradient(
            terminal_color,
            terminal_color_unnamed,
            interpolate=progressbar.terminal.Colors.interpolate,
        )
    )
    terminal_gradient_pair: tuple[progressbar.terminal.Color, ...] = (
        terminal_color,
        terminal_color_unnamed,
    )
    terminal_gradient_options: TerminalColorGradientOptions = {
        'interpolate': None,
    }
    terminal_gradient_starred: progressbar.terminal.ColorGradient = (
        progressbar.terminal.ColorGradient(
            *terminal_gradient_pair,
            **terminal_gradient_options,
        )
    )
    terminal_gradient_factory: collections.abc.Callable[
        ..., progressbar.terminal.ColorGradient
    ] = progressbar.terminal.ColorGradient
    terminal_gradient_init: collections.abc.Callable[..., None] = (
        progressbar.terminal.ColorGradient.__init__
    )
    terminal_gradient_subclass: progressbar.terminal.ColorGradient = (
        TerminalColorGradient(terminal_color, interpolate=None)
    )
    terminal_gradient_color: progressbar.terminal.Color = terminal_gradient(
        value=0.5
    )
    terminal_gradient_color_starred: progressbar.terminal.Color = (
        terminal_gradient(**terminal_value_options)
    )
    terminal_gradient_call: collections.abc.Callable[
        [float], progressbar.terminal.Color
    ] = terminal_gradient
    terminal_gradient_call_unbound: collections.abc.Callable[
        [progressbar.terminal.ColorGradient, float],
        progressbar.terminal.Color,
    ] = progressbar.terminal.ColorGradient.__call__
    terminal_gradient_steps: list[progressbar.terminal.Color] = list(
        map(terminal_gradient, [0.0, 1.0])
    )
    terminal_gradient_got: progressbar.terminal.Color = (
        terminal_gradient.get_color(value=0.5)
    )
    terminal_gradient_got_starred: progressbar.terminal.Color = (
        terminal_gradient.get_color(**terminal_value_options)
    )
    terminal_gradient_get_color: collections.abc.Callable[
        [float], progressbar.terminal.Color
    ] = terminal_gradient.get_color
    terminal_gradient_get_color_unbound: collections.abc.Callable[
        [progressbar.terminal.ColorGradient, float],
        progressbar.terminal.Color,
    ] = progressbar.terminal.ColorGradient.get_color
    terminal_gradient_colors: tuple[progressbar.terminal.Color, ...] = (
        terminal_gradient.colors
    )
    terminal_gradient_interpolate: (
        collections.abc.Callable[
            [progressbar.terminal.Color, progressbar.terminal.Color, float],
            progressbar.terminal.Color,
        ]
        | None
    ) = terminal_gradient.interpolate
    terminal_gradient_stepped.colors = terminal_gradient_pair
    terminal_gradient_stepped.interpolate = None
    terminal_gradient_blended.interpolate = (
        progressbar.terminal.Colors.interpolate
    )

    class TerminalRegisterOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `Colors.register`."""

        rgb: progressbar.terminal.RGB
        hls: progressbar.terminal.HSL | None
        name: str | None
        xterm: int | None

    class TerminalBlendOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `Colors.interpolate`."""

        color_a: progressbar.terminal.Color
        color_b: progressbar.terminal.Color
        step: float

    class TerminalColors(progressbar.terminal.Colors):
        """A `Colors` with the released signatures of its class methods."""

        @classmethod
        def register(
            cls,
            rgb: progressbar.terminal.RGB,
            hls: progressbar.terminal.HSL | None = None,
            name: str | None = None,
            xterm: int | None = None,
        ) -> progressbar.terminal.Color:
            """Hand the released arguments to `Colors.register`."""
            return super().register(rgb, hls, name, xterm)

        @classmethod
        def interpolate(
            cls,
            color_a: progressbar.terminal.Color,
            color_b: progressbar.terminal.Color,
            step: float,
        ) -> progressbar.terminal.Color:
            """Hand the released arguments to `Colors.interpolate`."""
            return super().interpolate(color_a, color_b, step)

    terminal_registry: progressbar.terminal.Colors = (
        progressbar.terminal.Colors()
    )
    terminal_registry_subclass: progressbar.terminal.Colors = TerminalColors()
    terminal_registered: progressbar.terminal.Color = (
        progressbar.terminal.Colors.register(
            rgb=terminal_rgb,
            hls=terminal_hsl,
            name='Aqua',
            xterm=14,
        )
    )
    terminal_registered_none: progressbar.terminal.Color = (
        progressbar.terminal.Colors.register(
            terminal_rgb,
            hls=None,
            name=None,
            xterm=None,
        )
    )
    terminal_registered_rgb_only: progressbar.terminal.Color = (
        progressbar.terminal.Colors.register(terminal_rgb)
    )
    terminal_register_options: TerminalRegisterOptions = {
        'rgb': terminal_rgb,
        'hls': None,
        'name': None,
        'xterm': None,
    }
    terminal_registered_starred: progressbar.terminal.Color = (
        progressbar.terminal.Colors.register(**terminal_register_options)
    )
    terminal_register: collections.abc.Callable[
        [
            progressbar.terminal.RGB,
            progressbar.terminal.HSL | None,
            str | None,
            int | None,
        ],
        progressbar.terminal.Color,
    ] = progressbar.terminal.Colors.register
    terminal_register_rgb_only: collections.abc.Callable[
        [progressbar.terminal.RGB], progressbar.terminal.Color
    ] = progressbar.terminal.Colors.register
    terminal_registered_mapped: list[progressbar.terminal.Color] = list(
        map(progressbar.terminal.Colors.register, [terminal_rgb])
    )
    terminal_blended: progressbar.terminal.Color = (
        progressbar.terminal.Colors.interpolate(
            color_a=terminal_color,
            color_b=terminal_color_unnamed,
            step=0.5,
        )
    )
    terminal_blend_options: TerminalBlendOptions = {
        'color_a': terminal_color,
        'color_b': terminal_color_unnamed,
        'step': 0.5,
    }
    terminal_blended_starred: progressbar.terminal.Color = (
        progressbar.terminal.Colors.interpolate(**terminal_blend_options)
    )
    terminal_blend: collections.abc.Callable[
        [progressbar.terminal.Color, progressbar.terminal.Color, float],
        progressbar.terminal.Color,
    ] = progressbar.terminal.Colors.interpolate
    terminal_by_hex: collections.defaultdict[
        str, list[progressbar.terminal.Color]
    ] = progressbar.terminal.Colors.by_hex
    terminal_by_hls: collections.defaultdict[
        progressbar.terminal.HSL, list[progressbar.terminal.Color]
    ] = progressbar.terminal.Colors.by_hls
    terminal_by_lowername: collections.defaultdict[
        str, list[progressbar.terminal.Color]
    ] = progressbar.terminal.Colors.by_lowername
    terminal_by_name: collections.defaultdict[
        str, list[progressbar.terminal.Color]
    ] = progressbar.terminal.Colors.by_name
    terminal_by_rgb: collections.defaultdict[
        progressbar.terminal.RGB, list[progressbar.terminal.Color]
    ] = progressbar.terminal.Colors.by_rgb
    terminal_by_xterm: dict[int, progressbar.terminal.Color] = (
        progressbar.terminal.Colors.by_xterm
    )
    terminal_by_name_found: list[progressbar.terminal.Color] = (
        progressbar.terminal.Colors.by_name['Aqua']
    )
    terminal_by_xterm_found: progressbar.terminal.Color = (
        progressbar.terminal.Colors.by_xterm[14]
    )

    class TerminalHueGradientOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `HueGradient`."""

        saturation: float
        lightness: float

    class TerminalHueGradient(progressbar.terminal.HueGradient):
        """A `HueGradient` with the released signatures of its methods."""

        def __init__(
            self,
            saturation: float = 100,
            lightness: float = 60,
        ) -> None:
            """Hand the released arguments to `HueGradient.__init__`."""
            super().__init__(saturation, lightness)

        def get_color(self, value: float) -> progressbar.terminal.Color:
            """Hand the released argument to `HueGradient.get_color`."""
            return super().get_color(value)

    terminal_hue_gradient: progressbar.terminal.HueGradient = (
        progressbar.terminal.HueGradient(saturation=100, lightness=60)
    )
    terminal_hue_gradient_default: progressbar.terminal.HueGradient = (
        progressbar.terminal.HueGradient()
    )
    terminal_hue_gradient_options: TerminalHueGradientOptions = {
        'saturation': 100,
        'lightness': 60,
    }
    terminal_hue_gradient_starred: progressbar.terminal.HueGradient = (
        progressbar.terminal.HueGradient(**terminal_hue_gradient_options)
    )
    terminal_hue_gradient_factory: collections.abc.Callable[
        [float, float], progressbar.terminal.HueGradient
    ] = progressbar.terminal.HueGradient
    terminal_hue_gradient_factory_default: collections.abc.Callable[
        [], progressbar.terminal.HueGradient
    ] = progressbar.terminal.HueGradient
    terminal_hue_gradient_init: collections.abc.Callable[..., None] = (
        progressbar.terminal.HueGradient.__init__
    )
    terminal_hue_gradient_subclass: progressbar.terminal.HueGradient = (
        TerminalHueGradient(100, 60)
    )
    terminal_hue_gradient_parent: progressbar.terminal.ColorGradient = (
        terminal_hue_gradient
    )
    terminal_hue_color: progressbar.terminal.Color = (
        terminal_hue_gradient.get_color(value=0.5)
    )
    terminal_hue_color_starred: progressbar.terminal.Color = (
        terminal_hue_gradient.get_color(**terminal_value_options)
    )
    terminal_hue_get_color: collections.abc.Callable[
        [float], progressbar.terminal.Color
    ] = terminal_hue_gradient.get_color
    terminal_hue_get_color_unbound: collections.abc.Callable[
        [progressbar.terminal.HueGradient, float],
        progressbar.terminal.Color,
    ] = progressbar.terminal.HueGradient.get_color

    def terminal_optional_color_members(
        color: progressbar.terminal.OptionalColor,
    ) -> (
        progressbar.terminal.Color | progressbar.terminal.ColorGradient | None
    ):
        """Return an `OptionalColor` as the union the release made it."""
        return color

    def terminal_optional_color_alias(
        color: (
            progressbar.terminal.Color
            | progressbar.terminal.ColorGradient
            | None
        ),
    ) -> progressbar.terminal.OptionalColor:
        """Return the union of the release as an `OptionalColor`."""
        return color

    terminal_optional_none: progressbar.terminal.OptionalColor = None
    terminal_optional_color: progressbar.terminal.OptionalColor = (
        terminal_color
    )
    terminal_optional_gradient: progressbar.terminal.OptionalColor = (
        terminal_gradient
    )

    class TerminalGetColorOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `get_color`."""

        value: float
        color: progressbar.terminal.OptionalColor

    terminal_got_color: progressbar.terminal.Color | None = (
        progressbar.terminal.get_color(value=0.5, color=terminal_gradient)
    )
    terminal_got_plain: progressbar.terminal.Color | None = (
        progressbar.terminal.get_color(0.5, terminal_color)
    )
    terminal_got_none: progressbar.terminal.Color | None = (
        progressbar.terminal.get_color(value=0.5, color=None)
    )
    terminal_get_color_options: TerminalGetColorOptions = {
        'value': 0.5,
        'color': None,
    }
    terminal_got_starred: progressbar.terminal.Color | None = (
        progressbar.terminal.get_color(**terminal_get_color_options)
    )
    terminal_get_color: collections.abc.Callable[
        [float, progressbar.terminal.OptionalColor],
        progressbar.terminal.Color | None,
    ] = progressbar.terminal.get_color

    class TerminalApplyColorsOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `apply_colors`."""

        text: str
        percentage: float | None
        fg: progressbar.terminal.OptionalColor
        bg: progressbar.terminal.OptionalColor
        fg_none: progressbar.terminal.Color | None
        bg_none: progressbar.terminal.Color | None

    terminal_applied: str = progressbar.terminal.apply_colors(
        text='spam',
        percentage=50.0,
        fg=terminal_color,
        bg=terminal_gradient,
        fg_none=terminal_color,
        bg_none=terminal_color_unnamed,
    )
    terminal_applied_none: str = progressbar.terminal.apply_colors(
        'spam',
        None,
        fg=None,
        bg=None,
        fg_none=None,
        bg_none=None,
    )
    terminal_applied_text_only: str = progressbar.terminal.apply_colors('spam')
    terminal_applied_extra: str = progressbar.terminal.apply_colors(
        'spam',
        50,
        eggs='bacon',
    )
    terminal_apply_colors_options: TerminalApplyColorsOptions = {
        'text': 'spam',
        'percentage': None,
        'fg': terminal_color,
        'bg': None,
        'fg_none': None,
        'bg_none': None,
    }
    terminal_applied_starred: str = progressbar.terminal.apply_colors(
        **terminal_apply_colors_options
    )
    terminal_apply_colors: collections.abc.Callable[..., str] = (
        progressbar.terminal.apply_colors
    )
    terminal_apply_colors_text: collections.abc.Callable[[str], str] = (
        progressbar.terminal.apply_colors
    )
    terminal_apply_colors_percentage: collections.abc.Callable[
        [str, float | None], str
    ] = progressbar.terminal.apply_colors
    terminal_applied_mapped: list[str] = list(
        map(progressbar.terminal.apply_colors, ['spam'], [50.0])
    )
    terminal_colors_aqua: progressbar.terminal.Color = (
        progressbar.terminal.colors.aqua
    )
    terminal_colors_aquamarine1: progressbar.terminal.Color = (
        progressbar.terminal.colors.aquamarine1
    )
    terminal_colors_aquamarine3: progressbar.terminal.Color = (
        progressbar.terminal.colors.aquamarine3
    )
    terminal_colors_bg_gradient: progressbar.terminal.ColorGradient = (
        progressbar.terminal.colors.bg_gradient
    )
    terminal_colors_black: progressbar.terminal.Color = (
        progressbar.terminal.colors.black
    )
    terminal_colors_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.blue
    )
    terminal_colors_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.blue1
    )
    terminal_colors_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.blue3
    )
    terminal_colors_blue_violet: progressbar.terminal.Color = (
        progressbar.terminal.colors.blue_violet
    )
    terminal_colors_cadet_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.cadet_blue
    )
    terminal_colors_chartreuse1: progressbar.terminal.Color = (
        progressbar.terminal.colors.chartreuse1
    )
    terminal_colors_chartreuse2: progressbar.terminal.Color = (
        progressbar.terminal.colors.chartreuse2
    )
    terminal_colors_chartreuse3: progressbar.terminal.Color = (
        progressbar.terminal.colors.chartreuse3
    )
    terminal_colors_chartreuse4: progressbar.terminal.Color = (
        progressbar.terminal.colors.chartreuse4
    )
    terminal_colors_cornflower_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.cornflower_blue
    )
    terminal_colors_cornsilk1: progressbar.terminal.Color = (
        progressbar.terminal.colors.cornsilk1
    )
    terminal_colors_cyan1: progressbar.terminal.Color = (
        progressbar.terminal.colors.cyan1
    )
    terminal_colors_cyan2: progressbar.terminal.Color = (
        progressbar.terminal.colors.cyan2
    )
    terminal_colors_cyan3: progressbar.terminal.Color = (
        progressbar.terminal.colors.cyan3
    )
    terminal_colors_dark_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_blue
    )
    terminal_colors_dark_cyan: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_cyan
    )
    terminal_colors_dark_goldenrod: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_goldenrod
    )
    terminal_colors_dark_gradient: progressbar.terminal.ColorGradient = (
        progressbar.terminal.colors.dark_gradient
    )
    terminal_colors_dark_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_green
    )
    terminal_colors_dark_khaki: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_khaki
    )
    terminal_colors_dark_magenta: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_magenta
    )
    terminal_colors_dark_olive_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_olive_green1
    )
    terminal_colors_dark_olive_green2: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_olive_green2
    )
    terminal_colors_dark_olive_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_olive_green3
    )
    terminal_colors_dark_orange: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_orange
    )
    terminal_colors_dark_orange3: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_orange3
    )
    terminal_colors_dark_red: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_red
    )
    terminal_colors_dark_sea_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_sea_green
    )
    terminal_colors_dark_sea_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_sea_green1
    )
    terminal_colors_dark_sea_green2: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_sea_green2
    )
    terminal_colors_dark_sea_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_sea_green3
    )
    terminal_colors_dark_sea_green4: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_sea_green4
    )
    terminal_colors_dark_slate_gray1: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_slate_gray1
    )
    terminal_colors_dark_slate_gray2: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_slate_gray2
    )
    terminal_colors_dark_slate_gray3: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_slate_gray3
    )
    terminal_colors_dark_turquoise: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_turquoise
    )
    terminal_colors_dark_violet: progressbar.terminal.Color = (
        progressbar.terminal.colors.dark_violet
    )
    terminal_colors_deep_pink1: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_pink1
    )
    terminal_colors_deep_pink2: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_pink2
    )
    terminal_colors_deep_pink3: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_pink3
    )
    terminal_colors_deep_pink4: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_pink4
    )
    terminal_colors_deep_sky_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_sky_blue1
    )
    terminal_colors_deep_sky_blue2: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_sky_blue2
    )
    terminal_colors_deep_sky_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_sky_blue3
    )
    terminal_colors_deep_sky_blue4: progressbar.terminal.Color = (
        progressbar.terminal.colors.deep_sky_blue4
    )
    terminal_colors_dodger_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.dodger_blue1
    )
    terminal_colors_dodger_blue2: progressbar.terminal.Color = (
        progressbar.terminal.colors.dodger_blue2
    )
    terminal_colors_dodger_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.dodger_blue3
    )
    terminal_colors_fuchsia: progressbar.terminal.Color = (
        progressbar.terminal.colors.fuchsia
    )
    terminal_colors_gold1: progressbar.terminal.Color = (
        progressbar.terminal.colors.gold1
    )
    terminal_colors_gold3: progressbar.terminal.Color = (
        progressbar.terminal.colors.gold3
    )
    terminal_colors_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.green1
    )
    terminal_colors_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.green3
    )
    terminal_colors_green4: progressbar.terminal.Color = (
        progressbar.terminal.colors.green4
    )
    terminal_colors_green_yellow: progressbar.terminal.Color = (
        progressbar.terminal.colors.green_yellow
    )
    terminal_colors_grey: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey
    )
    terminal_colors_grey0: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey0
    )
    terminal_colors_grey100: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey100
    )
    terminal_colors_grey11: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey11
    )
    terminal_colors_grey15: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey15
    )
    terminal_colors_grey19: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey19
    )
    terminal_colors_grey23: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey23
    )
    terminal_colors_grey27: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey27
    )
    terminal_colors_grey3: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey3
    )
    terminal_colors_grey30: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey30
    )
    terminal_colors_grey35: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey35
    )
    terminal_colors_grey37: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey37
    )
    terminal_colors_grey39: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey39
    )
    terminal_colors_grey42: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey42
    )
    terminal_colors_grey46: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey46
    )
    terminal_colors_grey50: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey50
    )
    terminal_colors_grey53: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey53
    )
    terminal_colors_grey54: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey54
    )
    terminal_colors_grey58: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey58
    )
    terminal_colors_grey62: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey62
    )
    terminal_colors_grey63: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey63
    )
    terminal_colors_grey66: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey66
    )
    terminal_colors_grey69: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey69
    )
    terminal_colors_grey7: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey7
    )
    terminal_colors_grey70: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey70
    )
    terminal_colors_grey74: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey74
    )
    terminal_colors_grey78: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey78
    )
    terminal_colors_grey82: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey82
    )
    terminal_colors_grey84: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey84
    )
    terminal_colors_grey85: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey85
    )
    terminal_colors_grey89: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey89
    )
    terminal_colors_grey93: progressbar.terminal.Color = (
        progressbar.terminal.colors.grey93
    )
    terminal_colors_honeydew2: progressbar.terminal.Color = (
        progressbar.terminal.colors.honeydew2
    )
    terminal_colors_hot_pink: progressbar.terminal.Color = (
        progressbar.terminal.colors.hot_pink
    )
    terminal_colors_hot_pink2: progressbar.terminal.Color = (
        progressbar.terminal.colors.hot_pink2
    )
    terminal_colors_hot_pink3: progressbar.terminal.Color = (
        progressbar.terminal.colors.hot_pink3
    )
    terminal_colors_indian_red: progressbar.terminal.Color = (
        progressbar.terminal.colors.indian_red
    )
    terminal_colors_indian_red1: progressbar.terminal.Color = (
        progressbar.terminal.colors.indian_red1
    )
    terminal_colors_khaki1: progressbar.terminal.Color = (
        progressbar.terminal.colors.khaki1
    )
    terminal_colors_khaki3: progressbar.terminal.Color = (
        progressbar.terminal.colors.khaki3
    )
    terminal_colors_light_coral: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_coral
    )
    terminal_colors_light_cyan1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_cyan1
    )
    terminal_colors_light_cyan3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_cyan3
    )
    terminal_colors_light_goldenrod1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_goldenrod1
    )
    terminal_colors_light_goldenrod2: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_goldenrod2
    )
    terminal_colors_light_goldenrod3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_goldenrod3
    )
    terminal_colors_light_gradient: progressbar.terminal.ColorGradient = (
        progressbar.terminal.colors.light_gradient
    )
    terminal_colors_light_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_green
    )
    terminal_colors_light_pink1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_pink1
    )
    terminal_colors_light_pink3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_pink3
    )
    terminal_colors_light_pink4: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_pink4
    )
    terminal_colors_light_salmon1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_salmon1
    )
    terminal_colors_light_salmon3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_salmon3
    )
    terminal_colors_light_sea_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_sea_green
    )
    terminal_colors_light_sky_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_sky_blue1
    )
    terminal_colors_light_sky_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_sky_blue3
    )
    terminal_colors_light_slate_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_slate_blue
    )
    terminal_colors_light_slate_grey: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_slate_grey
    )
    terminal_colors_light_steel_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_steel_blue
    )
    terminal_colors_light_steel_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_steel_blue1
    )
    terminal_colors_light_steel_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_steel_blue3
    )
    terminal_colors_light_yellow3: progressbar.terminal.Color = (
        progressbar.terminal.colors.light_yellow3
    )
    terminal_colors_lime: progressbar.terminal.Color = (
        progressbar.terminal.colors.lime
    )
    terminal_colors_magenta1: progressbar.terminal.Color = (
        progressbar.terminal.colors.magenta1
    )
    terminal_colors_magenta2: progressbar.terminal.Color = (
        progressbar.terminal.colors.magenta2
    )
    terminal_colors_magenta3: progressbar.terminal.Color = (
        progressbar.terminal.colors.magenta3
    )
    terminal_colors_maroon: progressbar.terminal.Color = (
        progressbar.terminal.colors.maroon
    )
    terminal_colors_medium_orchid: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_orchid
    )
    terminal_colors_medium_orchid1: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_orchid1
    )
    terminal_colors_medium_orchid3: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_orchid3
    )
    terminal_colors_medium_purple: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_purple
    )
    terminal_colors_medium_purple1: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_purple1
    )
    terminal_colors_medium_purple2: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_purple2
    )
    terminal_colors_medium_purple3: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_purple3
    )
    terminal_colors_medium_purple4: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_purple4
    )
    terminal_colors_medium_spring_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_spring_green
    )
    terminal_colors_medium_turquoise: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_turquoise
    )
    terminal_colors_medium_violet_red: progressbar.terminal.Color = (
        progressbar.terminal.colors.medium_violet_red
    )
    terminal_colors_misty_rose1: progressbar.terminal.Color = (
        progressbar.terminal.colors.misty_rose1
    )
    terminal_colors_misty_rose3: progressbar.terminal.Color = (
        progressbar.terminal.colors.misty_rose3
    )
    terminal_colors_navajo_white1: progressbar.terminal.Color = (
        progressbar.terminal.colors.navajo_white1
    )
    terminal_colors_navajo_white3: progressbar.terminal.Color = (
        progressbar.terminal.colors.navajo_white3
    )
    terminal_colors_navy: progressbar.terminal.Color = (
        progressbar.terminal.colors.navy
    )
    terminal_colors_navy_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.navy_blue
    )
    terminal_colors_olive: progressbar.terminal.Color = (
        progressbar.terminal.colors.olive
    )
    terminal_colors_orange1: progressbar.terminal.Color = (
        progressbar.terminal.colors.orange1
    )
    terminal_colors_orange3: progressbar.terminal.Color = (
        progressbar.terminal.colors.orange3
    )
    terminal_colors_orange4: progressbar.terminal.Color = (
        progressbar.terminal.colors.orange4
    )
    terminal_colors_orange_red1: progressbar.terminal.Color = (
        progressbar.terminal.colors.orange_red1
    )
    terminal_colors_orchid: progressbar.terminal.Color = (
        progressbar.terminal.colors.orchid
    )
    terminal_colors_orchid1: progressbar.terminal.Color = (
        progressbar.terminal.colors.orchid1
    )
    terminal_colors_orchid2: progressbar.terminal.Color = (
        progressbar.terminal.colors.orchid2
    )
    terminal_colors_pale_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.pale_green1
    )
    terminal_colors_pale_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.pale_green3
    )
    terminal_colors_pale_turquoise1: progressbar.terminal.Color = (
        progressbar.terminal.colors.pale_turquoise1
    )
    terminal_colors_pale_turquoise4: progressbar.terminal.Color = (
        progressbar.terminal.colors.pale_turquoise4
    )
    terminal_colors_pale_violet_red1: progressbar.terminal.Color = (
        progressbar.terminal.colors.pale_violet_red1
    )
    terminal_colors_pink1: progressbar.terminal.Color = (
        progressbar.terminal.colors.pink1
    )
    terminal_colors_pink3: progressbar.terminal.Color = (
        progressbar.terminal.colors.pink3
    )
    terminal_colors_plum1: progressbar.terminal.Color = (
        progressbar.terminal.colors.plum1
    )
    terminal_colors_plum2: progressbar.terminal.Color = (
        progressbar.terminal.colors.plum2
    )
    terminal_colors_plum3: progressbar.terminal.Color = (
        progressbar.terminal.colors.plum3
    )
    terminal_colors_plum4: progressbar.terminal.Color = (
        progressbar.terminal.colors.plum4
    )
    terminal_colors_purple: progressbar.terminal.Color = (
        progressbar.terminal.colors.purple
    )
    terminal_colors_purple3: progressbar.terminal.Color = (
        progressbar.terminal.colors.purple3
    )
    terminal_colors_purple4: progressbar.terminal.Color = (
        progressbar.terminal.colors.purple4
    )
    terminal_colors_rainbow: progressbar.terminal.HueGradient = (
        progressbar.terminal.colors.rainbow
    )
    terminal_colors_red1: progressbar.terminal.Color = (
        progressbar.terminal.colors.red1
    )
    terminal_colors_red3: progressbar.terminal.Color = (
        progressbar.terminal.colors.red3
    )
    terminal_colors_rosy_brown: progressbar.terminal.Color = (
        progressbar.terminal.colors.rosy_brown
    )
    terminal_colors_royal_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.royal_blue1
    )
    terminal_colors_salmon1: progressbar.terminal.Color = (
        progressbar.terminal.colors.salmon1
    )
    terminal_colors_sandy_brown: progressbar.terminal.Color = (
        progressbar.terminal.colors.sandy_brown
    )
    terminal_colors_sea_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.sea_green1
    )
    terminal_colors_sea_green2: progressbar.terminal.Color = (
        progressbar.terminal.colors.sea_green2
    )
    terminal_colors_sea_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.sea_green3
    )
    terminal_colors_silver: progressbar.terminal.Color = (
        progressbar.terminal.colors.silver
    )
    terminal_colors_sky_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.sky_blue1
    )
    terminal_colors_sky_blue2: progressbar.terminal.Color = (
        progressbar.terminal.colors.sky_blue2
    )
    terminal_colors_sky_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.sky_blue3
    )
    terminal_colors_slate_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.slate_blue1
    )
    terminal_colors_slate_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.slate_blue3
    )
    terminal_colors_spring_green1: progressbar.terminal.Color = (
        progressbar.terminal.colors.spring_green1
    )
    terminal_colors_spring_green2: progressbar.terminal.Color = (
        progressbar.terminal.colors.spring_green2
    )
    terminal_colors_spring_green3: progressbar.terminal.Color = (
        progressbar.terminal.colors.spring_green3
    )
    terminal_colors_spring_green4: progressbar.terminal.Color = (
        progressbar.terminal.colors.spring_green4
    )
    terminal_colors_steel_blue: progressbar.terminal.Color = (
        progressbar.terminal.colors.steel_blue
    )
    terminal_colors_steel_blue1: progressbar.terminal.Color = (
        progressbar.terminal.colors.steel_blue1
    )
    terminal_colors_steel_blue3: progressbar.terminal.Color = (
        progressbar.terminal.colors.steel_blue3
    )
    terminal_colors_tan: progressbar.terminal.Color = (
        progressbar.terminal.colors.tan
    )
    terminal_colors_teal: progressbar.terminal.Color = (
        progressbar.terminal.colors.teal
    )
    terminal_colors_thistle1: progressbar.terminal.Color = (
        progressbar.terminal.colors.thistle1
    )
    terminal_colors_thistle3: progressbar.terminal.Color = (
        progressbar.terminal.colors.thistle3
    )
    terminal_colors_turquoise2: progressbar.terminal.Color = (
        progressbar.terminal.colors.turquoise2
    )
    terminal_colors_turquoise4: progressbar.terminal.Color = (
        progressbar.terminal.colors.turquoise4
    )
    terminal_colors_violet: progressbar.terminal.Color = (
        progressbar.terminal.colors.violet
    )
    terminal_colors_wheat1: progressbar.terminal.Color = (
        progressbar.terminal.colors.wheat1
    )
    terminal_colors_wheat4: progressbar.terminal.Color = (
        progressbar.terminal.colors.wheat4
    )
    terminal_colors_white: progressbar.terminal.Color = (
        progressbar.terminal.colors.white
    )
    terminal_colors_yellow: progressbar.terminal.Color = (
        progressbar.terminal.colors.yellow
    )
    terminal_colors_yellow1: progressbar.terminal.Color = (
        progressbar.terminal.colors.yellow1
    )
    terminal_colors_yellow2: progressbar.terminal.Color = (
        progressbar.terminal.colors.yellow2
    )
    terminal_colors_yellow3: progressbar.terminal.Color = (
        progressbar.terminal.colors.yellow3
    )
    terminal_colors_yellow4: progressbar.terminal.Color = (
        progressbar.terminal.colors.yellow4
    )

    # Part 2: the names of progressbar.widgets. Where a checker rejects
    # the plain form on the release itself, the use takes another shape:
    # a class whose released `__init__` carries no annotation is
    # constructed through `functools.partial`, and a `__call__` with
    # unannotated parameters is handed on through its instance.
    widgets_stream: io.StringIO = io.StringIO()
    widgets_progress: progressbar.bar.ProgressBar = (
        progressbar.bar.ProgressBar(
            min_value=0,
            max_value=10,
            fd=widgets_stream,
        )
    )
    widgets_data: dict[str, typing.Any] = widgets_progress.data()

    class WidgetsAbsoluteETA(progressbar.widgets.AbsoluteETA):
        """A subclass of AbsoluteETA."""

    widgets_absolute_eta_partial: functools.partial[
        progressbar.widgets.AbsoluteETA
    ] = functools.partial(
        progressbar.widgets.AbsoluteETA,
        format_not_started='Estimated finish time:  ----/--/-- --:--:--',
        format_finished='Finished at: %(elapsed)s',
        format='Estimated finish time: %(eta)s',
    )
    widgets_absolute_eta: progressbar.widgets.AbsoluteETA = (
        widgets_absolute_eta_partial()
    )
    widgets_absolute_eta_class: collections.abc.Callable[
        ..., progressbar.widgets.AbsoluteETA
    ] = progressbar.widgets.AbsoluteETA

    class WidgetsAdaptiveETA(progressbar.widgets.AdaptiveETA):
        """AdaptiveETA with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            value: typing.Any = None,
            elapsed: typing.Any = None,
        ) -> str:
            """Render the estimate."""
            raise NotImplementedError

    class WidgetsAdaptiveETACall(typing.TypedDict, total=False):
        """The released optional parameters of AdaptiveETA.__call__."""

        value: typing.Any
        elapsed: typing.Any

    widgets_adaptive_eta_partial: functools.partial[
        progressbar.widgets.AdaptiveETA
    ] = functools.partial(
        progressbar.widgets.AdaptiveETA,
        exponential_smoothing=True,
        exponential_smoothing_factor=0.1,
    )
    widgets_adaptive_eta: progressbar.widgets.AdaptiveETA = (
        widgets_adaptive_eta_partial()
    )
    widgets_adaptive_eta_class: collections.abc.Callable[
        ..., progressbar.widgets.AdaptiveETA
    ] = progressbar.widgets.AdaptiveETA
    widgets_adaptive_eta_text: str = widgets_adaptive_eta(
        progress=widgets_progress,
        data=widgets_data,
        value=None,
        elapsed=None,
    )
    widgets_adaptive_eta_options: WidgetsAdaptiveETACall = {
        'value': 1,
        'elapsed': 2,
    }
    widgets_adaptive_eta_starred: str = widgets_adaptive_eta(
        widgets_progress,
        widgets_data,
        **widgets_adaptive_eta_options,
    )
    widgets_adaptive_eta_call: collections.abc.Callable[..., str] = (
        widgets_adaptive_eta
    )

    class WidgetsAdaptiveTransferSpeed(
        progressbar.widgets.AdaptiveTransferSpeed
    ):
        """AdaptiveTransferSpeed with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: typing.Any,
            value: typing.Any = None,
            total_seconds_elapsed: typing.Any = None,
        ) -> str:
            """Render the speed."""
            raise NotImplementedError

    class WidgetsAdaptiveTransferSpeedCall(typing.TypedDict, total=False):
        """The released optional parameters of the call."""

        value: typing.Any
        total_seconds_elapsed: typing.Any

    widgets_adaptive_speed: progressbar.widgets.AdaptiveTransferSpeed = (
        progressbar.widgets.AdaptiveTransferSpeed(unit='B')
    )
    widgets_adaptive_speed_class: collections.abc.Callable[
        ..., progressbar.widgets.AdaptiveTransferSpeed
    ] = progressbar.widgets.AdaptiveTransferSpeed
    widgets_adaptive_speed_text: str = widgets_adaptive_speed(
        progress=widgets_progress,
        data=widgets_data,
        value=None,
        total_seconds_elapsed=None,
    )
    widgets_adaptive_speed_options: WidgetsAdaptiveTransferSpeedCall = {
        'value': 1,
        'total_seconds_elapsed': 2,
    }
    widgets_adaptive_speed_starred: str = widgets_adaptive_speed(
        widgets_progress,
        widgets_data,
        **widgets_adaptive_speed_options,
    )
    widgets_adaptive_speed_call: collections.abc.Callable[..., str] = (
        widgets_adaptive_speed
    )

    class WidgetsAnimatedMarker(progressbar.widgets.AnimatedMarker):
        """AnimatedMarker with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: typing.Any = None,
        ) -> str:
            """Render the marker."""
            raise NotImplementedError

    class WidgetsAnimatedMarkerCall(typing.TypedDict, total=False):
        """The released optional parameters of AnimatedMarker.__call__."""

        width: typing.Any

    class WidgetsAnimatedMarkerInit(typing.TypedDict, total=False):
        """The released parameters of AnimatedMarker.__init__."""

        markers: str
        default: str | None
        fill: str
        marker_wrap: str | tuple[str | None, str | None] | None
        fill_wrap: str | tuple[str | None, str | None] | None
        color_cycle: int | None

    class WidgetsAnimatedMarkerFactory(typing.Protocol):
        """The released signature of AnimatedMarker.__init__."""

        def __call__(
            self,
            markers: str = '|/-\\',
            default: str | None = None,
            fill: str = '',
            marker_wrap: str | tuple[str | None, str | None] | None = None,
            fill_wrap: str | tuple[str | None, str | None] | None = None,
            color_cycle: int | None = None,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.AnimatedMarker:
            """Construct the widget."""
            raise NotImplementedError

    widgets_animated_marker: progressbar.widgets.AnimatedMarker = (
        progressbar.widgets.AnimatedMarker(
            markers='|/-\\',
            default=None,
            fill='',
            marker_wrap=None,
            fill_wrap=None,
            color_cycle=None,
        )
    )
    widgets_animated_marker_init: WidgetsAnimatedMarkerInit = {
        'markers': '|/-\\',
        'default': None,
        'fill': '',
        'marker_wrap': ('<', '>'),
        'fill_wrap': None,
        'color_cycle': 30,
    }
    widgets_animated_marker_starred: progressbar.widgets.AnimatedMarker = (
        progressbar.widgets.AnimatedMarker(**widgets_animated_marker_init)
    )
    widgets_animated_marker_factory: WidgetsAnimatedMarkerFactory = (
        progressbar.widgets.AnimatedMarker
    )
    widgets_animated_marker_init_function: collections.abc.Callable[
        ..., None
    ] = progressbar.widgets.AnimatedMarker.__init__
    widgets_rotating_marker: progressbar.widgets.RotatingMarker = (
        progressbar.widgets.RotatingMarker(markers='|/-\\')
    )
    widgets_rotating_marker_class: type[progressbar.widgets.AnimatedMarker] = (
        progressbar.widgets.RotatingMarker
    )
    widgets_animated_marker_text: str = widgets_animated_marker(
        progress=widgets_progress,
        data=widgets_data,
        width=None,
    )
    widgets_animated_marker_options: WidgetsAnimatedMarkerCall = {
        'width': 10,
    }
    widgets_animated_marker_starred_text: str = widgets_animated_marker(
        widgets_progress,
        widgets_data,
        **widgets_animated_marker_options,
    )
    widgets_animated_marker_call: collections.abc.Callable[..., str] = (
        widgets_animated_marker
    )

    class WidgetsAutoWidth(progressbar.widgets.AutoWidthWidgetBase):
        """A concrete AutoWidthWidgetBase."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
        ) -> str:
            """Render at the given width."""
            raise NotImplementedError

    widgets_auto_width: progressbar.widgets.AutoWidthWidgetBase = (
        WidgetsAutoWidth(min_width=None, max_width=None)
    )
    widgets_auto_width_class: collections.abc.Callable[
        ..., progressbar.widgets.AutoWidthWidgetBase
    ] = progressbar.widgets.AutoWidthWidgetBase

    class WidgetsBar(progressbar.widgets.Bar):
        """Bar with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
            color: bool = True,
        ) -> str:
            """Render the bar through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                width=width,
                color=color,
            )
            return text

    class WidgetsBarCall(typing.TypedDict, total=False):
        """The released optional parameters of Bar.__call__."""

        width: int
        color: bool

    class WidgetsBarInit(typing.TypedDict, total=False):
        """The released parameters of Bar.__init__."""

        marker: typing.Any
        left: typing.Any
        right: typing.Any
        fill: typing.Any
        fill_left: typing.Any
        marker_wrap: typing.Any

    class WidgetsBarFactory(typing.Protocol):
        """The released signature of Bar.__init__."""

        def __call__(
            self,
            marker: typing.Any = ...,
            left: typing.Any = ...,
            right: typing.Any = ...,
            fill: typing.Any = ...,
            fill_left: typing.Any = ...,
            marker_wrap: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.Bar:
            """Construct the widget."""
            raise NotImplementedError

    widgets_bar_partial: functools.partial[progressbar.widgets.Bar] = (
        functools.partial(
            progressbar.widgets.Bar,
            marker='#',
            left='|',
            right='|',
            fill=' ',
            fill_left=True,
            marker_wrap=None,
        )
    )
    widgets_bar: progressbar.widgets.Bar = widgets_bar_partial()
    widgets_bar_init: WidgetsBarInit = {
        'marker': '#',
        'left': '|',
        'right': '|',
        'fill': ' ',
        'fill_left': True,
        'marker_wrap': None,
    }
    widgets_bar_starred: functools.partial[progressbar.widgets.Bar] = (
        functools.partial(progressbar.widgets.Bar, **widgets_bar_init)
    )
    widgets_bar_factory: WidgetsBarFactory = progressbar.widgets.Bar
    widgets_bar_text: str = widgets_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
        color=True,
    )
    widgets_bar_options: WidgetsBarCall = {'width': 10, 'color': False}
    widgets_bar_starred_text: str = widgets_bar(
        widgets_progress,
        widgets_data,
        **widgets_bar_options,
    )
    widgets_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.Bar.__call__
    )

    class WidgetsBouncingBar(progressbar.widgets.BouncingBar):
        """BouncingBar with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
            color: bool = True,
        ) -> str:
            """Render the bar through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                width=width,
                color=color,
            )
            return text

    class WidgetsBouncingBarCall(typing.TypedDict, total=False):
        """The released optional parameters of BouncingBar.__call__."""

        width: int
        color: bool

    widgets_bouncing_bar_partial: functools.partial[
        progressbar.widgets.BouncingBar
    ] = functools.partial(
        progressbar.widgets.BouncingBar,
        marker='#',
        left='|',
        right='|',
        fill=' ',
        fill_left=True,
        marker_wrap=None,
    )
    widgets_bouncing_bar: progressbar.widgets.BouncingBar = (
        widgets_bouncing_bar_partial()
    )
    widgets_bouncing_bar_class: collections.abc.Callable[
        ..., progressbar.widgets.BouncingBar
    ] = progressbar.widgets.BouncingBar
    widgets_bouncing_bar_text: str = widgets_bouncing_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
        color=True,
    )
    widgets_bouncing_bar_options: WidgetsBouncingBarCall = {
        'width': 10,
        'color': False,
    }
    widgets_bouncing_bar_starred_text: str = widgets_bouncing_bar(
        widgets_progress,
        widgets_data,
        **widgets_bouncing_bar_options,
    )
    widgets_bouncing_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.BouncingBar.__call__
    )

    class WidgetsColoredMixin(progressbar.widgets.ColoredMixin):
        """A subclass of ColoredMixin."""

    widgets_colored_mixin: progressbar.widgets.ColoredMixin = (
        progressbar.widgets.ColoredMixin()
    )
    widgets_colored_mixin_class: collections.abc.Callable[
        ..., progressbar.widgets.ColoredMixin
    ] = progressbar.widgets.ColoredMixin

    class WidgetsCounter(progressbar.widgets.Counter):
        """Counter with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: typing.Any = None,
        ) -> str:
            """Render the count through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsCounterCall(typing.TypedDict, total=False):
        """The released optional parameters of Counter.__call__."""

        format: typing.Any

    widgets_counter: progressbar.widgets.Counter = progressbar.widgets.Counter(
        format='%(value)d'
    )
    widgets_counter_class: collections.abc.Callable[
        ..., progressbar.widgets.Counter
    ] = progressbar.widgets.Counter
    widgets_counter_text: str = widgets_counter(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_counter_options: WidgetsCounterCall = {'format': '%(value)d'}
    widgets_counter_starred_text: str = widgets_counter(
        widgets_progress,
        widgets_data,
        **widgets_counter_options,
    )
    widgets_counter_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.Counter.__call__
    )

    class WidgetsCurrentTime(progressbar.widgets.CurrentTime):
        """CurrentTime with the released signatures of its methods."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: str | None = None,
        ) -> str:
            """Render the time through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

        def current_datetime(self) -> datetime.datetime:
            """Return the moment to show."""
            raise NotImplementedError

        def current_time(self) -> datetime.time:
            """Return the time of day to show."""
            raise NotImplementedError

    class WidgetsCurrentTimeCall(typing.TypedDict, total=False):
        """The released optional parameters of CurrentTime.__call__."""

        format: str | None

    class WidgetsCurrentTimeInit(typing.TypedDict, total=False):
        """The released parameters of CurrentTime.__init__."""

        format: typing.Any
        microseconds: typing.Any

    class WidgetsCurrentTimeFactory(typing.Protocol):
        """The released signature of CurrentTime.__init__."""

        def __call__(
            self,
            format: typing.Any = ...,
            microseconds: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.CurrentTime:
            """Construct the widget."""
            raise NotImplementedError

    widgets_current_time_partial: functools.partial[
        progressbar.widgets.CurrentTime
    ] = functools.partial(
        progressbar.widgets.CurrentTime,
        format='Current Time: %(current_time)s',
        microseconds=False,
    )
    widgets_current_time: progressbar.widgets.CurrentTime = (
        widgets_current_time_partial()
    )
    widgets_current_time_init: WidgetsCurrentTimeInit = {
        'format': 'Current Time: %(current_time)s',
        'microseconds': True,
    }
    widgets_current_time_starred: functools.partial[
        progressbar.widgets.CurrentTime
    ] = functools.partial(
        progressbar.widgets.CurrentTime,
        **widgets_current_time_init,
    )
    widgets_current_time_factory: WidgetsCurrentTimeFactory = (
        progressbar.widgets.CurrentTime
    )
    widgets_current_time_text: str = widgets_current_time(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_current_time_options: WidgetsCurrentTimeCall = {
        'format': '%(current_time)s',
    }
    widgets_current_time_starred_text: str = widgets_current_time(
        widgets_progress,
        widgets_data,
        **widgets_current_time_options,
    )
    widgets_current_time_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.CurrentTime.__call__
    )
    widgets_current_datetime_bound: collections.abc.Callable[
        [], datetime.datetime
    ] = widgets_current_time.current_datetime
    widgets_current_datetime_function: collections.abc.Callable[
        [progressbar.widgets.CurrentTime], datetime.datetime
    ] = progressbar.widgets.CurrentTime.current_datetime
    widgets_current_datetime: datetime.datetime = (
        widgets_current_datetime_bound()
    )
    widgets_current_time_bound: collections.abc.Callable[[], datetime.time] = (
        widgets_current_time.current_time
    )
    widgets_current_time_function: collections.abc.Callable[
        [progressbar.widgets.CurrentTime], datetime.time
    ] = progressbar.widgets.CurrentTime.current_time
    widgets_current_time_of_day: datetime.time = widgets_current_time_bound()

    class WidgetsDataSize(progressbar.widgets.DataSize):
        """DataSize with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: str | None = None,
        ) -> str:
            """Render the size through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsDataSizeCall(typing.TypedDict, total=False):
        """The released optional parameters of DataSize.__call__."""

        format: str | None

    class WidgetsDataSizeInit(typing.TypedDict, total=False):
        """The released parameters of DataSize.__init__."""

        variable: typing.Any
        format: typing.Any
        unit: typing.Any
        prefixes: typing.Any

    class WidgetsDataSizeFactory(typing.Protocol):
        """The released signature of DataSize.__init__."""

        def __call__(
            self,
            variable: typing.Any = ...,
            format: typing.Any = ...,
            unit: typing.Any = ...,
            prefixes: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.DataSize:
            """Construct the widget."""
            raise NotImplementedError

    widgets_data_size_partial: functools.partial[
        progressbar.widgets.DataSize
    ] = functools.partial(
        progressbar.widgets.DataSize,
        variable='value',
        format='%(scaled)5.1f %(prefix)s%(unit)s',
        unit='B',
        prefixes=('', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi', 'Yi'),
    )
    widgets_data_size: progressbar.widgets.DataSize = (
        widgets_data_size_partial()
    )
    widgets_data_size_init: WidgetsDataSizeInit = {
        'variable': 'value',
        'format': '%(scaled)5.1f %(prefix)s%(unit)s',
        'unit': 'B',
        'prefixes': ('', 'Ki', 'Mi'),
    }
    widgets_data_size_starred: functools.partial[
        progressbar.widgets.DataSize
    ] = functools.partial(
        progressbar.widgets.DataSize,
        **widgets_data_size_init,
    )
    widgets_data_size_factory: WidgetsDataSizeFactory = (
        progressbar.widgets.DataSize
    )
    widgets_data_size_text: str = widgets_data_size(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_data_size_options: WidgetsDataSizeCall = {
        'format': '%(scaled)5.1f %(prefix)s%(unit)s',
    }
    widgets_data_size_starred_text: str = widgets_data_size(
        widgets_progress,
        widgets_data,
        **widgets_data_size_options,
    )
    widgets_data_size_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.DataSize.__call__
    )

    class WidgetsDynamicMessage(progressbar.widgets.DynamicMessage):
        """A subclass of DynamicMessage."""

    widgets_dynamic_message_partial: functools.partial[
        progressbar.widgets.DynamicMessage
    ] = functools.partial(
        progressbar.widgets.DynamicMessage,
        name='spam',
        format='{name}: {formatted_value}',
        width=6,
        precision=3,
    )
    widgets_dynamic_message: progressbar.widgets.DynamicMessage = (
        widgets_dynamic_message_partial()
    )
    widgets_dynamic_message_class: collections.abc.Callable[
        ..., progressbar.widgets.DynamicMessage
    ] = progressbar.widgets.DynamicMessage

    class WidgetsETA(progressbar.widgets.ETA):
        """ETA with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            value: typing.Any = None,
            elapsed: typing.Any = None,
        ) -> str:
            """Render the estimate."""
            raise NotImplementedError

    class WidgetsETACall(typing.TypedDict, total=False):
        """The released optional parameters of ETA.__call__."""

        value: typing.Any
        elapsed: typing.Any

    class WidgetsETAInit(typing.TypedDict, total=False):
        """The released parameters of ETA.__init__."""

        format_not_started: typing.Any
        format_finished: typing.Any
        format: typing.Any
        format_zero: typing.Any
        format_na: typing.Any

    class WidgetsETAFactory(typing.Protocol):
        """The released signature of ETA.__init__."""

        def __call__(
            self,
            format_not_started: typing.Any = ...,
            format_finished: typing.Any = ...,
            format: typing.Any = ...,
            format_zero: typing.Any = ...,
            format_na: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.ETA:
            """Construct the widget."""
            raise NotImplementedError

    widgets_eta_partial: functools.partial[progressbar.widgets.ETA] = (
        functools.partial(
            progressbar.widgets.ETA,
            format_not_started='ETA:  --:--:--',
            format_finished='Time: %(elapsed)8s',
            format='ETA:  %(eta)8s',
            format_zero='ETA:  00:00:00',
            format_na='ETA:      N/A',
        )
    )
    widgets_eta: progressbar.widgets.ETA = widgets_eta_partial()
    widgets_eta_init: WidgetsETAInit = {
        'format_not_started': 'ETA:  --:--:--',
        'format_finished': 'Time: %(elapsed)8s',
        'format': 'ETA:  %(eta)8s',
        'format_zero': 'ETA:  00:00:00',
        'format_na': 'ETA:      N/A',
    }
    widgets_eta_starred: functools.partial[progressbar.widgets.ETA] = (
        functools.partial(progressbar.widgets.ETA, **widgets_eta_init)
    )
    widgets_eta_factory: WidgetsETAFactory = progressbar.widgets.ETA
    widgets_eta_text: str = widgets_eta(
        progress=widgets_progress,
        data=widgets_data,
        value=None,
        elapsed=None,
    )
    widgets_eta_options: WidgetsETACall = {'value': 1, 'elapsed': 2}
    widgets_eta_starred_text: str = widgets_eta(
        widgets_progress,
        widgets_data,
        **widgets_eta_options,
    )
    widgets_eta_call: collections.abc.Callable[..., str] = widgets_eta

    class WidgetsFileTransferSpeed(progressbar.widgets.FileTransferSpeed):
        """FileTransferSpeed with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: typing.Any,
            value: typing.Any = None,
            total_seconds_elapsed: typing.Any = None,
        ) -> str:
            """Render the speed."""
            raise NotImplementedError

    class WidgetsFileTransferSpeedCall(typing.TypedDict, total=False):
        """The released optional parameters of the call."""

        value: typing.Any
        total_seconds_elapsed: typing.Any

    class WidgetsFileTransferSpeedInit(typing.TypedDict, total=False):
        """The released parameters of FileTransferSpeed.__init__."""

        format: typing.Any
        inverse_format: typing.Any
        unit: typing.Any
        prefixes: typing.Any

    class WidgetsFileTransferSpeedFactory(typing.Protocol):
        """The released signature of FileTransferSpeed.__init__."""

        def __call__(
            self,
            format: typing.Any = ...,
            inverse_format: typing.Any = ...,
            unit: typing.Any = ...,
            prefixes: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.FileTransferSpeed:
            """Construct the widget."""
            raise NotImplementedError

    widgets_file_speed_partial: functools.partial[
        progressbar.widgets.FileTransferSpeed
    ] = functools.partial(
        progressbar.widgets.FileTransferSpeed,
        format='%(scaled)5.1f %(prefix)s%(unit)-s/s',
        inverse_format='%(scaled)5.1f s/%(prefix)s%(unit)-s',
        unit='B',
        prefixes=('', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi', 'Yi'),
    )
    widgets_file_speed: progressbar.widgets.FileTransferSpeed = (
        widgets_file_speed_partial()
    )
    widgets_file_speed_init: WidgetsFileTransferSpeedInit = {
        'format': '%(scaled)5.1f %(prefix)s%(unit)-s/s',
        'inverse_format': '%(scaled)5.1f s/%(prefix)s%(unit)-s',
        'unit': 'B',
        'prefixes': ('', 'Ki', 'Mi'),
    }
    widgets_file_speed_starred: functools.partial[
        progressbar.widgets.FileTransferSpeed
    ] = functools.partial(
        progressbar.widgets.FileTransferSpeed,
        **widgets_file_speed_init,
    )
    widgets_file_speed_factory: WidgetsFileTransferSpeedFactory = (
        progressbar.widgets.FileTransferSpeed
    )
    widgets_file_speed_text: str = widgets_file_speed(
        progress=widgets_progress,
        data=widgets_data,
        value=None,
        total_seconds_elapsed=None,
    )
    widgets_file_speed_options: WidgetsFileTransferSpeedCall = {
        'value': 1,
        'total_seconds_elapsed': 2,
    }
    widgets_file_speed_starred_text: str = widgets_file_speed(
        widgets_progress,
        widgets_data,
        **widgets_file_speed_options,
    )
    widgets_file_speed_call: collections.abc.Callable[..., str] = (
        widgets_file_speed
    )

    class WidgetsFormatCustomText(progressbar.widgets.FormatCustomText):
        """FormatCustomText with the released signatures of its methods."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: str | None = None,
        ) -> str:
            """Render the text through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

        def update_mapping(self, **mapping: typing.Any) -> None:
            """Update the mapping through the released method."""
            super().update_mapping(**mapping)

    class WidgetsFormatCustomTextCall(typing.TypedDict, total=False):
        """The released optional parameters of the call."""

        format: str | None

    widgets_custom_text: progressbar.widgets.FormatCustomText = (
        progressbar.widgets.FormatCustomText(
            format='Spam: %(spam).1f kg, eggs: %(eggs)d',
            mapping=None,
        )
    )
    widgets_custom_text_class: collections.abc.Callable[
        ..., progressbar.widgets.FormatCustomText
    ] = progressbar.widgets.FormatCustomText
    widgets_custom_text_text: str = widgets_custom_text(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_custom_text_options: WidgetsFormatCustomTextCall = {
        'format': 'Spam: %(spam).1f kg',
    }
    widgets_custom_text_starred_text: str = widgets_custom_text(
        widgets_progress,
        widgets_data,
        **widgets_custom_text_options,
    )
    widgets_custom_text_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.FormatCustomText.__call__
    )
    widgets_custom_text_updated: None = widgets_custom_text.update_mapping(
        spam=0.25,
        eggs=3,
    )
    widgets_custom_text_update: collections.abc.Callable[..., None] = (
        progressbar.widgets.FormatCustomText.update_mapping
    )

    class WidgetsFormatLabel(progressbar.widgets.FormatLabel):
        """FormatLabel with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: str | None = None,
        ) -> str:
            """Render the label through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsFormatLabelCall(typing.TypedDict, total=False):
        """The released optional parameters of FormatLabel.__call__."""

        format: str | None

    widgets_format_label: progressbar.widgets.FormatLabel = (
        progressbar.widgets.FormatLabel(format='%(value)d')
    )
    widgets_format_label_class: collections.abc.Callable[
        ..., progressbar.widgets.FormatLabel
    ] = progressbar.widgets.FormatLabel
    widgets_format_label_text: str = widgets_format_label(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_format_label_options: WidgetsFormatLabelCall = {
        'format': '%(elapsed)s',
    }
    widgets_format_label_starred_text: str = widgets_format_label(
        widgets_progress,
        widgets_data,
        **widgets_format_label_options,
    )
    widgets_format_label_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.FormatLabel.__call__
    )

    class WidgetsFormatLabelBar(progressbar.widgets.FormatLabelBar):
        """A subclass of FormatLabelBar."""

    class WidgetsFormatLabelBarCall(typing.TypedDict, total=False):
        """The released optional parameters of FormatLabelBar.__call__."""

        width: int
        format: str | None

    widgets_format_label_bar: progressbar.widgets.FormatLabelBar = (
        progressbar.widgets.FormatLabelBar(format='%(value)d')
    )
    widgets_format_label_bar_class: collections.abc.Callable[
        ..., progressbar.widgets.FormatLabelBar
    ] = progressbar.widgets.FormatLabelBar
    widgets_format_label_bar_text: str = widgets_format_label_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
        format=None,
    )
    widgets_format_label_bar_options: WidgetsFormatLabelBarCall = {
        'width': 10,
        'format': '%(value)d',
    }
    widgets_format_label_bar_starred_text: str = widgets_format_label_bar(
        widgets_progress,
        widgets_data,
        **widgets_format_label_bar_options,
    )
    widgets_format_label_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.FormatLabelBar.__call__
    )

    class WidgetsGranularBar(progressbar.widgets.GranularBar):
        """GranularBar with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
        ) -> str:
            """Render the bar through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                width=width,
            )
            return text

    class WidgetsGranularBarCall(typing.TypedDict, total=False):
        """The released optional parameters of GranularBar.__call__."""

        width: int

    class WidgetsGranularBarInit(typing.TypedDict, total=False):
        """The released parameters of GranularBar.__init__."""

        markers: typing.Any
        left: typing.Any
        right: typing.Any

    class WidgetsGranularBarFactory(typing.Protocol):
        """The released signature of GranularBar.__init__."""

        def __call__(
            self,
            markers: typing.Any = ...,
            left: typing.Any = ...,
            right: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.GranularBar:
            """Construct the widget."""
            raise NotImplementedError

    widgets_granular_bar_partial: functools.partial[
        progressbar.widgets.GranularBar
    ] = functools.partial(
        progressbar.widgets.GranularBar,
        markers=' .oO',
        left='|',
        right='|',
    )
    widgets_granular_bar: progressbar.widgets.GranularBar = (
        widgets_granular_bar_partial()
    )
    widgets_granular_bar_init: WidgetsGranularBarInit = {
        'markers': ' .oO',
        'left': '[',
        'right': ']',
    }
    widgets_granular_bar_starred: functools.partial[
        progressbar.widgets.GranularBar
    ] = functools.partial(
        progressbar.widgets.GranularBar,
        **widgets_granular_bar_init,
    )
    widgets_granular_bar_factory: WidgetsGranularBarFactory = (
        progressbar.widgets.GranularBar
    )
    widgets_granular_bar_text: str = widgets_granular_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
    )
    widgets_granular_bar_options: WidgetsGranularBarCall = {'width': 10}
    widgets_granular_bar_starred_text: str = widgets_granular_bar(
        widgets_progress,
        widgets_data,
        **widgets_granular_bar_options,
    )
    widgets_granular_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.GranularBar.__call__
    )

    class WidgetsJobStatusBar(progressbar.widgets.JobStatusBar):
        """JobStatusBar with the released attributes and signatures."""

        success_fg_color: progressbar.terminal.Color | None = (
            progressbar.terminal.colors.green
        )
        success_bg_color: progressbar.terminal.Color | None = None
        failure_fg_color: progressbar.terminal.Color | None = (
            progressbar.terminal.colors.red
        )
        failure_bg_color: progressbar.terminal.Color | None = None

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
            color: bool = True,
        ) -> str:
            """Render the bar through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                width=width,
                color=color,
            )
            return text

        def get_job_markers(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
        ) -> list[str]:
            """Return the markers through the released method."""
            return super().get_job_markers(progress=progress)

    class WidgetsJobStatusBarCall(typing.TypedDict, total=False):
        """The released optional parameters of JobStatusBar.__call__."""

        width: int
        color: bool

    class WidgetsJobStatusBarInit(typing.TypedDict, total=False):
        """The released optional parameters of JobStatusBar.__init__."""

        left: typing.Any
        right: typing.Any
        fill: typing.Any
        fill_left: typing.Any
        success_fg_color: typing.Any
        success_bg_color: typing.Any
        success_marker: typing.Any
        failure_fg_color: typing.Any
        failure_bg_color: typing.Any
        failure_marker: typing.Any

    class WidgetsJobStatusBarFactory(typing.Protocol):
        """The released signature of JobStatusBar.__init__."""

        def __call__(
            self,
            name: str,
            left: typing.Any = ...,
            right: typing.Any = ...,
            fill: typing.Any = ...,
            fill_left: typing.Any = ...,
            success_fg_color: typing.Any = ...,
            success_bg_color: typing.Any = ...,
            success_marker: typing.Any = ...,
            failure_fg_color: typing.Any = ...,
            failure_bg_color: typing.Any = ...,
            failure_marker: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.JobStatusBar:
            """Construct the widget."""
            raise NotImplementedError

    widgets_job_status_bar: progressbar.widgets.JobStatusBar = (
        progressbar.widgets.JobStatusBar(
            name='jobs',
            left='|',
            right='|',
            fill=' ',
            fill_left=True,
            success_fg_color=progressbar.terminal.colors.green,
            success_bg_color=None,
            success_marker='#',
            failure_fg_color=progressbar.terminal.colors.red,
            failure_bg_color=None,
            failure_marker='X',
        )
    )
    widgets_job_status_bar_init: WidgetsJobStatusBarInit = {
        'left': '[',
        'right': ']',
        'fill': ' ',
        'fill_left': False,
        'success_fg_color': None,
        'success_bg_color': progressbar.terminal.colors.green,
        'success_marker': '+',
        'failure_fg_color': None,
        'failure_bg_color': progressbar.terminal.colors.red,
        'failure_marker': '-',
    }
    widgets_job_status_bar_starred: progressbar.widgets.JobStatusBar = (
        progressbar.widgets.JobStatusBar(
            name='jobs',
            **widgets_job_status_bar_init,
        )
    )
    widgets_job_status_bar_factory: WidgetsJobStatusBarFactory = (
        progressbar.widgets.JobStatusBar
    )
    widgets_job_status_bar_text: str = widgets_job_status_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
        color=True,
    )
    widgets_job_status_bar_options: WidgetsJobStatusBarCall = {
        'width': 10,
        'color': False,
    }
    widgets_job_status_bar_starred_text: str = widgets_job_status_bar(
        widgets_progress,
        widgets_data,
        **widgets_job_status_bar_options,
    )
    widgets_job_status_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.JobStatusBar.__call__
    )
    widgets_job_markers: list[str] = widgets_job_status_bar.get_job_markers(
        progress=widgets_progress,
    )

    class WidgetsGetJobMarkers(typing.TypedDict, total=False):
        """The released parameters of JobStatusBar.get_job_markers."""

        progress: progressbar.bar.ProgressBarMixinBase

    widgets_job_markers_options: WidgetsGetJobMarkers = {
        'progress': widgets_progress,
    }
    widgets_job_markers_starred: list[str] = (
        widgets_job_status_bar.get_job_markers(**widgets_job_markers_options)
    )
    widgets_get_job_markers: collections.abc.Callable[
        [
            progressbar.widgets.JobStatusBar,
            progressbar.bar.ProgressBarMixinBase,
        ],
        list[str],
    ] = progressbar.widgets.JobStatusBar.get_job_markers
    widgets_failure_bg_color: progressbar.terminal.Color | None = (
        progressbar.widgets.JobStatusBar.failure_bg_color
    )
    widgets_success_bg_color: progressbar.terminal.Color | None = (
        progressbar.widgets.JobStatusBar.success_bg_color
    )
    widgets_failure_fg_color: progressbar.terminal.Color | None = (
        progressbar.widgets.JobStatusBar.failure_fg_color
    )
    widgets_success_fg_color: progressbar.terminal.Color | None = (
        progressbar.widgets.JobStatusBar.success_fg_color
    )
    widgets_red: progressbar.terminal.Color = progressbar.terminal.colors.red
    widgets_green: progressbar.terminal.Color = (
        progressbar.terminal.colors.green
    )

    class WidgetsMultiProgressBar(progressbar.widgets.MultiProgressBar):
        """MultiProgressBar with the released signature of get_values."""

        def get_values(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> list[float]:
            """Return the values through the released method."""
            values: list[float] = super().get_values(
                progress=progress,
                data=data,
            )
            return values

    widgets_multi_progress_bar_partial: functools.partial[
        progressbar.widgets.MultiProgressBar
    ] = functools.partial(
        progressbar.widgets.MultiProgressBar,
        name='jobs',
        markers=' .oO',
    )
    widgets_multi_progress_bar: progressbar.widgets.MultiProgressBar = (
        widgets_multi_progress_bar_partial()
    )
    widgets_multi_progress_bar_class: collections.abc.Callable[
        ..., progressbar.widgets.MultiProgressBar
    ] = progressbar.widgets.MultiProgressBar
    widgets_multi_progress_values: list[float] = (
        widgets_multi_progress_bar.get_values(
            progress=widgets_progress,
            data=widgets_data,
        )
    )

    class WidgetsMultiProgressGetValues(typing.TypedDict, total=False):
        """The released parameters of MultiProgressBar.get_values."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_multi_progress_options: WidgetsMultiProgressGetValues = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_multi_progress_starred: list[float] = (
        widgets_multi_progress_bar.get_values(
            **widgets_multi_progress_options,
        )
    )
    widgets_multi_progress_get_values: collections.abc.Callable[
        ..., list[float]
    ] = progressbar.widgets.MultiProgressBar.get_values

    class WidgetsMultiRangeBar(progressbar.widgets.MultiRangeBar):
        """MultiRangeBar with the released signatures of its methods."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            width: int = 0,
            color: bool = True,
        ) -> str:
            """Render the bar through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                width=width,
                color=color,
            )
            return text

        def get_values(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> list[float]:
            """Return the amount of every range."""
            raise NotImplementedError

    class WidgetsMultiRangeBarCall(typing.TypedDict, total=False):
        """The released optional parameters of MultiRangeBar.__call__."""

        width: int
        color: bool

    class WidgetsMultiRangeBarInit(typing.TypedDict, total=False):
        """The released parameters of MultiRangeBar.__init__."""

        name: typing.Any
        markers: typing.Any

    class WidgetsMultiRangeBarFactory(typing.Protocol):
        """The released signature of MultiRangeBar.__init__."""

        def __call__(
            self,
            name: typing.Any,
            markers: typing.Any,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.MultiRangeBar:
            """Construct the widget."""
            raise NotImplementedError

    widgets_multi_range_bar: progressbar.widgets.MultiRangeBar = (
        progressbar.widgets.MultiRangeBar(name='ranges', markers=['x', 'y'])
    )
    widgets_multi_range_bar_init: WidgetsMultiRangeBarInit = {
        'name': 'ranges',
        'markers': ['x', 'y'],
    }
    widgets_multi_range_bar_starred: progressbar.widgets.MultiRangeBar = (
        progressbar.widgets.MultiRangeBar(**widgets_multi_range_bar_init)
    )
    widgets_multi_range_bar_factory: WidgetsMultiRangeBarFactory = (
        progressbar.widgets.MultiRangeBar
    )
    widgets_multi_range_bar_text: str = widgets_multi_range_bar(
        progress=widgets_progress,
        data=widgets_data,
        width=10,
        color=True,
    )
    widgets_multi_range_bar_options: WidgetsMultiRangeBarCall = {
        'width': 10,
        'color': False,
    }
    widgets_multi_range_bar_starred_text: str = widgets_multi_range_bar(
        widgets_progress,
        widgets_data,
        **widgets_multi_range_bar_options,
    )
    widgets_multi_range_bar_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.MultiRangeBar.__call__
    )
    widgets_multi_range_bar.get_values(
        progress=widgets_progress,
        data=widgets_data,
    )

    class WidgetsMultiRangeGetValues(typing.TypedDict, total=False):
        """The released parameters of MultiRangeBar.get_values."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_multi_range_options: WidgetsMultiRangeGetValues = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_multi_range_bar.get_values(**widgets_multi_range_options)
    widgets_multi_range_get_values: collections.abc.Callable[
        ..., list[float]
    ] = progressbar.widgets.MultiRangeBar.get_values

    class WidgetsPercentage(progressbar.widgets.Percentage):
        """Percentage with the released signature of get_format."""

        def get_format(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: typing.Any = None,
        ) -> str:
            """Return the format through the released method."""
            text: str = super().get_format(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsPercentageGetFormat(typing.TypedDict, total=False):
        """The released optional parameters of Percentage.get_format."""

        format: typing.Any

    class WidgetsPercentageInit(typing.TypedDict, total=False):
        """The released parameters of Percentage.__init__."""

        format: typing.Any
        na: typing.Any

    class WidgetsPercentageFactory(typing.Protocol):
        """The released signature of Percentage.__init__."""

        def __call__(
            self,
            format: typing.Any = ...,
            na: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.Percentage:
            """Construct the widget."""
            raise NotImplementedError

    widgets_percentage: progressbar.widgets.Percentage = (
        progressbar.widgets.Percentage(format='%(percentage)3d%%', na='N/A%%')
    )
    widgets_percentage_init: WidgetsPercentageInit = {
        'format': '%(percentage)3d%%',
        'na': 'N/A%%',
    }
    widgets_percentage_starred: progressbar.widgets.Percentage = (
        progressbar.widgets.Percentage(**widgets_percentage_init)
    )
    widgets_percentage_factory: WidgetsPercentageFactory = (
        progressbar.widgets.Percentage
    )
    widgets_percentage_init_function: collections.abc.Callable[..., None] = (
        progressbar.widgets.Percentage.__init__
    )
    widgets_percentage_format: str = widgets_percentage.get_format(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_percentage_options: WidgetsPercentageGetFormat = {
        'format': '%(percentage)3d%%',
    }
    widgets_percentage_starred_format: str = widgets_percentage.get_format(
        widgets_progress,
        widgets_data,
        **widgets_percentage_options,
    )
    widgets_percentage_get_format: collections.abc.Callable[..., str] = (
        progressbar.widgets.Percentage.get_format
    )

    class WidgetsPercentageLabelBar(progressbar.widgets.PercentageLabelBar):
        """A subclass of PercentageLabelBar."""

    widgets_percentage_label_bar: progressbar.widgets.PercentageLabelBar = (
        progressbar.widgets.PercentageLabelBar(
            format='%(percentage)2d%%',
            na='N/A%%',
        )
    )
    widgets_percentage_label_bar_class: collections.abc.Callable[
        ..., progressbar.widgets.PercentageLabelBar
    ] = progressbar.widgets.PercentageLabelBar

    class WidgetsPostfix(progressbar.widgets.Postfix):
        """Postfix with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> str:
            """Render the postfix through the released call."""
            return super().__call__(progress=progress, data=data)

    class WidgetsPostfixInit(typing.TypedDict, total=False):
        """The released parameters of Postfix.__init__."""

        name: typing.Any
        prefix: typing.Any
        separator: typing.Any

    class WidgetsPostfixFactory(typing.Protocol):
        """The released signature of Postfix.__init__."""

        def __call__(
            self,
            name: typing.Any = ...,
            prefix: typing.Any = ...,
            separator: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.Postfix:
            """Construct the widget."""
            raise NotImplementedError

    widgets_postfix: progressbar.widgets.Postfix = progressbar.widgets.Postfix(
        name='postfix',
        prefix=' ',
        separator=', ',
    )
    widgets_postfix_init: WidgetsPostfixInit = {
        'name': 'postfix',
        'prefix': ' ',
        'separator': ', ',
    }
    widgets_postfix_starred: progressbar.widgets.Postfix = (
        progressbar.widgets.Postfix(**widgets_postfix_init)
    )
    widgets_postfix_factory: WidgetsPostfixFactory = (
        progressbar.widgets.Postfix
    )
    widgets_postfix_init_function: collections.abc.Callable[..., None] = (
        progressbar.widgets.Postfix.__init__
    )
    widgets_postfix_text: str = widgets_postfix(
        progress=widgets_progress,
        data=widgets_data,
    )

    class WidgetsPostfixCall(typing.TypedDict, total=False):
        """The released parameters of Postfix.__call__."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_postfix_options: WidgetsPostfixCall = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_postfix_starred_text: str = widgets_postfix(
        **widgets_postfix_options,
    )
    widgets_postfix_call: collections.abc.Callable[
        [
            progressbar.widgets.Postfix,
            progressbar.bar.ProgressBarMixinBase,
            dict[str, typing.Any],
        ],
        str,
    ] = progressbar.widgets.Postfix.__call__

    class WidgetsReverseBar(progressbar.widgets.ReverseBar):
        """A subclass of ReverseBar."""

    widgets_reverse_bar_partial: functools.partial[
        progressbar.widgets.ReverseBar
    ] = functools.partial(
        progressbar.widgets.ReverseBar,
        marker='#',
        left='|',
        right='|',
        fill=' ',
        fill_left=False,
    )
    widgets_reverse_bar: progressbar.widgets.ReverseBar = (
        widgets_reverse_bar_partial()
    )
    widgets_reverse_bar_class: collections.abc.Callable[
        ..., progressbar.widgets.ReverseBar
    ] = progressbar.widgets.ReverseBar

    class WidgetsSamplesMixin(progressbar.widgets.SamplesMixin):
        """SamplesMixin with the released signatures of its methods."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            delta: bool = False,
        ) -> typing.Any:
            """Return the samples through the released call."""
            return super().__call__(
                progress=progress,
                data=data,
                delta=delta,
            )

        def get_sample_times(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> collections.deque[datetime.datetime]:
            """Return the sample times through the released method."""
            times: collections.deque[datetime.datetime] = (
                super().get_sample_times(progress=progress, data=data)
            )
            return times

        def get_sample_values(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> collections.deque[float]:
            """Return the sample values through the released method."""
            values: collections.deque[float] = super().get_sample_values(
                progress=progress,
                data=data,
            )
            return values

    class WidgetsPlainSamplesMixin(progressbar.widgets.SamplesMixin):
        """A subclass of SamplesMixin that overrides nothing."""

    class WidgetsSamplesMixinCall(typing.TypedDict, total=False):
        """The released optional parameters of SamplesMixin.__call__."""

        delta: bool

    class WidgetsSamplesMixinInit(typing.TypedDict, total=False):
        """The released parameters of SamplesMixin.__init__."""

        samples: datetime.timedelta | int
        key_prefix: typing.Any

    class WidgetsSamplesMixinFactory(typing.Protocol):
        """The released signature of SamplesMixin.__init__."""

        def __call__(
            self,
            samples: datetime.timedelta | int = 2,
            key_prefix: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.SamplesMixin:
            """Construct the widget."""
            raise NotImplementedError

    widgets_samples_mixin: progressbar.widgets.SamplesMixin = (
        WidgetsPlainSamplesMixin(
            samples=datetime.timedelta(seconds=2),
            key_prefix=None,
        )
    )
    widgets_samples_mixin_init: WidgetsSamplesMixinInit = {
        'samples': 2,
        'key_prefix': 'spam',
    }
    widgets_samples_mixin_starred: progressbar.widgets.SamplesMixin = (
        WidgetsPlainSamplesMixin(**widgets_samples_mixin_init)
    )
    widgets_samples_mixin_factory: WidgetsSamplesMixinFactory = (
        progressbar.widgets.SamplesMixin
    )
    widgets_samples: tuple[object, object] = widgets_samples_mixin(
        progress=widgets_progress,
        data=widgets_data,
        delta=False,
    )
    widgets_samples_mixin_options: WidgetsSamplesMixinCall = {'delta': True}
    widgets_samples_starred: tuple[object, object] = widgets_samples_mixin(
        widgets_progress,
        widgets_data,
        **widgets_samples_mixin_options,
    )
    widgets_samples_mixin_call: collections.abc.Callable[
        ..., tuple[object, object]
    ] = progressbar.widgets.SamplesMixin.__call__
    widgets_sample_times: collections.deque[datetime.datetime] = (
        widgets_samples_mixin.get_sample_times(
            progress=widgets_progress,
            data=widgets_data,
        )
    )

    class WidgetsGetSampleTimes(typing.TypedDict, total=False):
        """The released parameters of SamplesMixin.get_sample_times."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_sample_times_options: WidgetsGetSampleTimes = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_sample_times_starred: collections.deque[datetime.datetime] = (
        widgets_samples_mixin.get_sample_times(
            **widgets_sample_times_options,
        )
    )
    widgets_get_sample_times: collections.abc.Callable[
        ..., collections.deque[datetime.datetime]
    ] = progressbar.widgets.SamplesMixin.get_sample_times
    widgets_sample_values: collections.deque[float] = (
        widgets_samples_mixin.get_sample_values(
            progress=widgets_progress,
            data=widgets_data,
        )
    )

    class WidgetsGetSampleValues(typing.TypedDict, total=False):
        """The released parameters of SamplesMixin.get_sample_values."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_sample_values_options: WidgetsGetSampleValues = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_sample_values_starred: collections.deque[float] = (
        widgets_samples_mixin.get_sample_values(
            **widgets_sample_values_options,
        )
    )
    widgets_get_sample_values: collections.abc.Callable[
        ..., collections.deque[float]
    ] = progressbar.widgets.SamplesMixin.get_sample_values

    class WidgetsSimpleProgress(progressbar.widgets.SimpleProgress):
        """SimpleProgress with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: typing.Any = None,
        ) -> str:
            """Render the progress through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsSimpleProgressCall(typing.TypedDict, total=False):
        """The released optional parameters of SimpleProgress.__call__."""

        format: typing.Any

    class WidgetsSimpleProgressInit(typing.TypedDict, total=False):
        """The released parameters of SimpleProgress.__init__."""

        format: typing.Any

    class WidgetsSimpleProgressFactory(typing.Protocol):
        """The released signature of SimpleProgress.__init__."""

        def __call__(
            self,
            format: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.SimpleProgress:
            """Construct the widget."""
            raise NotImplementedError

    widgets_simple_progress: progressbar.widgets.SimpleProgress = (
        progressbar.widgets.SimpleProgress(
            format='%(value_s)s of %(max_value_s)s',
        )
    )
    widgets_simple_progress_init: WidgetsSimpleProgressInit = {
        'format': '%(value_s)s of %(max_value_s)s',
    }
    widgets_simple_progress_starred: progressbar.widgets.SimpleProgress = (
        progressbar.widgets.SimpleProgress(**widgets_simple_progress_init)
    )
    widgets_simple_progress_factory: WidgetsSimpleProgressFactory = (
        progressbar.widgets.SimpleProgress
    )
    widgets_simple_progress_init_function: collections.abc.Callable[
        ..., None
    ] = progressbar.widgets.SimpleProgress.__init__
    widgets_simple_progress_text: str = widgets_simple_progress(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_simple_progress_options: WidgetsSimpleProgressCall = {
        'format': '%(value_s)s/%(max_value_s)s',
    }
    widgets_simple_progress_starred_text: str = widgets_simple_progress(
        widgets_progress,
        widgets_data,
        **widgets_simple_progress_options,
    )
    widgets_simple_progress_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.SimpleProgress.__call__
    )

    class WidgetsSmoothingETA(progressbar.widgets.SmoothingETA):
        """SmoothingETA with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            value: typing.Any = None,
            elapsed: typing.Any = None,
        ) -> str:
            """Render the estimate."""
            raise NotImplementedError

    class WidgetsSmoothingETACall(typing.TypedDict, total=False):
        """The released optional parameters of SmoothingETA.__call__."""

        value: typing.Any
        elapsed: typing.Any

    widgets_smoothing_eta: progressbar.widgets.SmoothingETA = (
        progressbar.widgets.SmoothingETA(smoothing_parameters=None)
    )
    widgets_smoothing_eta_class: collections.abc.Callable[
        ..., progressbar.widgets.SmoothingETA
    ] = progressbar.widgets.SmoothingETA
    widgets_smoothing_eta_text: str = widgets_smoothing_eta(
        progress=widgets_progress,
        data=widgets_data,
        value=None,
        elapsed=None,
    )
    widgets_smoothing_eta_options: WidgetsSmoothingETACall = {
        'value': 1,
        'elapsed': 2,
    }
    widgets_smoothing_eta_starred_text: str = widgets_smoothing_eta(
        widgets_progress,
        widgets_data,
        **widgets_smoothing_eta_options,
    )
    widgets_smoothing_eta_call: collections.abc.Callable[..., str] = (
        widgets_smoothing_eta
    )

    class WidgetsFixedColors(progressbar.widgets.TFixedColors):
        """TFixedColors with one more key."""

        underline_none: progressbar.terminal.Color | None

    widgets_fixed_colors: progressbar.widgets.TFixedColors = (
        progressbar.widgets.TFixedColors(
            fg_none=progressbar.terminal.colors.red,
            bg_none=None,
        )
    )
    widgets_fixed_colors_literal: progressbar.widgets.TFixedColors = {
        'fg_none': None,
        'bg_none': progressbar.terminal.colors.green,
    }
    widgets_fixed_colors_class: collections.abc.Callable[
        ..., progressbar.widgets.TFixedColors
    ] = progressbar.widgets.TFixedColors
    widgets_fixed_fg: progressbar.terminal.Color | None = widgets_fixed_colors[
        'fg_none'
    ]
    widgets_fixed_bg: progressbar.terminal.Color | None = widgets_fixed_colors[
        'bg_none'
    ]

    class WidgetsGradientColors(progressbar.widgets.TGradientColors):
        """TGradientColors with one more key."""

        underline: progressbar.terminal.OptionalColor

    widgets_gradient_colors: progressbar.widgets.TGradientColors = (
        progressbar.widgets.TGradientColors(
            fg=progressbar.terminal.colors.red,
            bg=None,
        )
    )
    widgets_gradient_colors_literal: progressbar.widgets.TGradientColors = {
        'fg': None,
        'bg': progressbar.terminal.colors.green,
    }
    widgets_gradient_colors_class: collections.abc.Callable[
        ..., progressbar.widgets.TGradientColors
    ] = progressbar.widgets.TGradientColors
    widgets_gradient_fg: progressbar.terminal.OptionalColor = (
        widgets_gradient_colors['fg']
    )
    widgets_gradient_bg: progressbar.terminal.OptionalColor = (
        widgets_gradient_colors['bg']
    )

    class WidgetsTimeSensitive(progressbar.widgets.TimeSensitiveWidgetBase):
        """A concrete TimeSensitiveWidgetBase."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> str:
            """Render the widget."""
            raise NotImplementedError

    widgets_time_sensitive: progressbar.widgets.TimeSensitiveWidgetBase = (
        WidgetsTimeSensitive(min_width=None, max_width=None)
    )
    widgets_time_sensitive_class: collections.abc.Callable[
        ..., progressbar.widgets.TimeSensitiveWidgetBase
    ] = progressbar.widgets.TimeSensitiveWidgetBase
    widgets_time_sensitive_interval: datetime.timedelta = (
        progressbar.widgets.TimeSensitiveWidgetBase.INTERVAL
    )

    class WidgetsTimer(progressbar.widgets.Timer):
        """A subclass of Timer."""

    widgets_timer: progressbar.widgets.Timer = progressbar.widgets.Timer(
        format='Elapsed Time: %(elapsed)s',
    )
    widgets_timer_class: collections.abc.Callable[
        ..., progressbar.widgets.Timer
    ] = progressbar.widgets.Timer

    class WidgetsUnitProgress(progressbar.widgets.UnitProgress):
        """UnitProgress with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> str:
            """Render the progress through the released call."""
            return super().__call__(progress=progress, data=data)

    class WidgetsUnitProgressInit(typing.TypedDict, total=False):
        """The released parameters of UnitProgress.__init__."""

        unit: typing.Any
        unit_scale: typing.Any

    class WidgetsUnitProgressFactory(typing.Protocol):
        """The released signature of UnitProgress.__init__."""

        def __call__(
            self,
            unit: typing.Any = ...,
            unit_scale: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.UnitProgress:
            """Construct the widget."""
            raise NotImplementedError

    widgets_unit_progress: progressbar.widgets.UnitProgress = (
        progressbar.widgets.UnitProgress(unit='B', unit_scale=True)
    )
    widgets_unit_progress_init: WidgetsUnitProgressInit = {
        'unit': 'it',
        'unit_scale': False,
    }
    widgets_unit_progress_starred: progressbar.widgets.UnitProgress = (
        progressbar.widgets.UnitProgress(**widgets_unit_progress_init)
    )
    widgets_unit_progress_factory: WidgetsUnitProgressFactory = (
        progressbar.widgets.UnitProgress
    )
    widgets_unit_progress_init_function: collections.abc.Callable[
        ..., None
    ] = progressbar.widgets.UnitProgress.__init__
    widgets_unit_progress_text: str = widgets_unit_progress(
        progress=widgets_progress,
        data=widgets_data,
    )

    class WidgetsUnitProgressCall(typing.TypedDict, total=False):
        """The released parameters of UnitProgress.__call__."""

        progress: progressbar.bar.ProgressBarMixinBase
        data: dict[str, typing.Any]

    widgets_unit_progress_options: WidgetsUnitProgressCall = {
        'progress': widgets_progress,
        'data': widgets_data,
    }
    widgets_unit_progress_starred_text: str = widgets_unit_progress(
        **widgets_unit_progress_options,
    )
    widgets_unit_progress_call: collections.abc.Callable[
        [
            progressbar.widgets.UnitProgress,
            progressbar.bar.ProgressBarMixinBase,
            dict[str, typing.Any],
        ],
        str,
    ] = progressbar.widgets.UnitProgress.__call__

    class WidgetsVariable(progressbar.widgets.Variable):
        """Variable with the released signature of its call."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
            format: str | None = None,
        ) -> str:
            """Render the variable through the released call."""
            text: str = super().__call__(
                progress=progress,
                data=data,
                format=format,
            )
            return text

    class WidgetsVariableCall(typing.TypedDict, total=False):
        """The released optional parameters of Variable.__call__."""

        format: str | None

    class WidgetsVariableInit(typing.TypedDict, total=False):
        """The released parameters of Variable.__init__."""

        name: typing.Any
        format: typing.Any
        width: typing.Any
        precision: typing.Any

    class WidgetsVariableFactory(typing.Protocol):
        """The released signature of Variable.__init__."""

        def __call__(
            self,
            name: typing.Any,
            format: typing.Any = ...,
            width: typing.Any = ...,
            precision: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.Variable:
            """Construct the widget."""
            raise NotImplementedError

    widgets_variable_partial: functools.partial[
        progressbar.widgets.Variable
    ] = functools.partial(
        progressbar.widgets.Variable,
        name='spam',
        format='{name}: {formatted_value}',
        width=6,
        precision=3,
    )
    widgets_variable: progressbar.widgets.Variable = widgets_variable_partial()
    widgets_variable_init: WidgetsVariableInit = {
        'name': 'eggs',
        'format': '{name}: {value}',
        'width': 8,
        'precision': 2,
    }
    widgets_variable_starred: functools.partial[
        progressbar.widgets.Variable
    ] = functools.partial(
        progressbar.widgets.Variable,
        **widgets_variable_init,
    )
    widgets_variable_factory: WidgetsVariableFactory = (
        progressbar.widgets.Variable
    )
    widgets_variable_text: str = widgets_variable(
        progress=widgets_progress,
        data=widgets_data,
        format=None,
    )
    widgets_variable_options: WidgetsVariableCall = {
        'format': '{name}: {value}',
    }
    widgets_variable_starred_text: str = widgets_variable(
        widgets_progress,
        widgets_data,
        **widgets_variable_options,
    )
    widgets_variable_call: collections.abc.Callable[..., str] = (
        progressbar.widgets.Variable.__call__
    )

    class WidgetsWidgetBase(progressbar.widgets.WidgetBase):
        """A concrete WidgetBase with the released uses_colors."""

        def __call__(
            self,
            progress: progressbar.bar.ProgressBarMixinBase,
            data: dict[str, typing.Any],
        ) -> str:
            """Render the widget."""
            raise NotImplementedError

        @functools.cached_property
        def uses_colors(self) -> bool:
            """Report the released property."""
            uses_colors: bool = super().uses_colors
            return uses_colors

    class WidgetsWidgetBaseInit(typing.TypedDict, total=False):
        """The released keyword parameters of WidgetBase.__init__."""

        fixed_colors: typing.Any
        gradient_colors: typing.Any

    class WidgetsWidgetBaseFactory(typing.Protocol):
        """The released signature of WidgetBase.__init__."""

        def __call__(
            self,
            *args: typing.Any,
            fixed_colors: typing.Any = ...,
            gradient_colors: typing.Any = ...,
            **kwargs: typing.Any,
        ) -> progressbar.widgets.WidgetBase:
            """Construct the widget."""
            raise NotImplementedError

    widgets_widget_base: progressbar.widgets.WidgetBase = WidgetsWidgetBase(
        fixed_colors=None,
        gradient_colors=None,
    )
    widgets_widget_base_init: WidgetsWidgetBaseInit = {
        'fixed_colors': {'fg_none': progressbar.terminal.colors.red},
        'gradient_colors': widgets_gradient_colors,
    }
    widgets_widget_base_starred: progressbar.widgets.WidgetBase = (
        WidgetsWidgetBase(**widgets_widget_base_init)
    )
    widgets_widget_base_factory: WidgetsWidgetBaseFactory = (
        progressbar.widgets.WidgetBase
    )
    widgets_uses_colors: bool = widgets_bar.uses_colors

    core_description: str = progressbar.__about__.__description__

    progressbar.__main__.main(argv=None)
    progressbar.__main__.main(argv=['--help'])
    core_main: collections.abc.Callable[[list[str] | None], None] = (
        progressbar.__main__.main
    )

    class CoreMainOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `progressbar.__main__.main`."""

        argv: list[str] | None

    core_main_options: CoreMainOptions = {'argv': None}
    progressbar.__main__.main(**core_main_options)

    def core_square(value: int) -> int:
        """Return the square of the value, as the function the verbs run."""
        return value * value

    async def core_answer() -> int:
        """Return a number, as the awaitable that `gather` waits for."""
        return 42

    core_aimap: collections.abc.AsyncIterator[typing.Any] = (
        progressbar._parallel._async.aimap(core_square, [1, 2], [3, 4])
    )
    core_aimap_short: collections.abc.AsyncIterator[typing.Any] = (
        progressbar._parallel.aimap(core_square, [1, 2])
    )
    core_aimap_callback: collections.abc.Callable[
        ..., collections.abc.AsyncIterator[typing.Any]
    ] = progressbar._parallel._async.aimap
    core_aimap_short_callback: collections.abc.Callable[
        ..., collections.abc.AsyncIterator[typing.Any]
    ] = progressbar._parallel.aimap

    core_aimap_unordered: collections.abc.AsyncIterator[
        tuple[typing.Any, typing.Any]
    ] = progressbar._parallel._async.aimap_unordered(core_square, [1, 2])
    core_aimap_unordered_short: collections.abc.AsyncIterator[
        tuple[typing.Any, typing.Any]
    ] = progressbar._parallel.aimap_unordered(core_square, [1, 2])
    core_aimap_unordered_callback: collections.abc.Callable[
        ..., collections.abc.AsyncIterator[tuple[typing.Any, typing.Any]]
    ] = progressbar._parallel._async.aimap_unordered
    core_aimap_unordered_short_callback: collections.abc.Callable[
        ..., collections.abc.AsyncIterator[tuple[typing.Any, typing.Any]]
    ] = progressbar._parallel.aimap_unordered

    core_amap: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel._async.amap(core_square, [1, 2], [3, 4])
    core_amap_short: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel.amap(core_square, [1, 2])
    core_amap_callback: collections.abc.Callable[
        ..., collections.abc.Awaitable[list[typing.Any]]
    ] = progressbar._parallel._async.amap
    core_amap_short_callback: collections.abc.Callable[
        ..., collections.abc.Awaitable[list[typing.Any]]
    ] = progressbar._parallel.amap

    class CoreGatherOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `gather`."""

        return_exceptions: bool
        bar: typing.Any
        poll_interval: float
        timeout: float | None

    core_gather_options: CoreGatherOptions = {
        'return_exceptions': False,
        'bar': 'plain',
        'poll_interval': 0.1,
        'timeout': None,
    }
    core_gather: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel._async.gather(
        core_answer(),
        core_answer(),
        return_exceptions=True,
        bar='plain',
        poll_interval=0.5,
        timeout=None,
    )
    core_gather_short: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel.gather(core_answer(), timeout=1.5)
    core_gather_starred: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel._async.gather(
        *[core_answer(), core_answer()], **core_gather_options
    )
    core_gather_short_starred: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel.gather(core_answer(), **core_gather_options)
    core_gather_callback: collections.abc.Callable[
        ..., collections.abc.Awaitable[list[typing.Any]]
    ] = progressbar._parallel._async.gather
    core_gather_short_callback: collections.abc.Callable[
        ..., collections.abc.Awaitable[list[typing.Any]]
    ] = progressbar._parallel.gather

    core_task_bar: progressbar.bar.ProgressBar | None = (
        progressbar._parallel._common.current_task_bar()
    )
    core_task_bar_short: progressbar.bar.ProgressBar | None = (
        progressbar._parallel.current_task_bar()
    )
    core_task_bar_callback: collections.abc.Callable[
        [], progressbar.bar.ProgressBar | None
    ] = progressbar._parallel._common.current_task_bar
    core_task_bar_short_callback: collections.abc.Callable[
        [], progressbar.bar.ProgressBar | None
    ] = progressbar._parallel.current_task_bar

    class CoreRunOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `run`."""

        check: bool
        capture_output: bool
        text: bool
        shell: bool
        cwd: typing.Any
        env: typing.Any

    core_run_options: CoreRunOptions = {
        'check': True,
        'capture_output': True,
        'text': True,
        'shell': False,
        'cwd': None,
        'env': None,
    }
    core_run: list[subprocess.CompletedProcess[typing.Any]] = (
        progressbar._parallel._shell.run(
            ['echo', '{}'],
            ['spam', 'eggs'],
            check=True,
            capture_output=True,
            text=True,
            shell=False,
            cwd=None,
            env=None,
        )
    )
    core_run_short: list[subprocess.CompletedProcess[typing.Any]] = (
        progressbar._parallel.run(['echo', '{}'], ['spam'])
    )
    core_run_starred: list[subprocess.CompletedProcess[typing.Any]] = (
        progressbar._parallel._shell.run(
            *(['echo', '{}'], ['spam']), **core_run_options
        )
    )
    core_run_short_starred: list[subprocess.CompletedProcess[typing.Any]] = (
        progressbar._parallel.run(['echo', '{}'], ['spam'], **core_run_options)
    )
    core_run_callback: collections.abc.Callable[
        ..., list[subprocess.CompletedProcess[typing.Any]]
    ] = progressbar._parallel._shell.run
    core_run_short_callback: collections.abc.Callable[
        ..., list[subprocess.CompletedProcess[typing.Any]]
    ] = progressbar._parallel.run

    def core_add(left: int, right: int) -> int:
        """Return the sum, as the function that takes two iterables."""
        return left + right

    core_iterables: list[list[int]] = [[1, 2], [3, 4]]

    class CoreAsyncOptions(typing.TypedDict, total=False):
        """The keywords the released async verbs hand to their run."""

        concurrency: int | None
        workers: int | None
        bar: typing.Any
        on_error: str
        timeout: float | None
        poll_interval: float

    core_async_options: CoreAsyncOptions = {
        'concurrency': 2,
        'workers': None,
        'bar': 'plain',
        'on_error': 'raise',
        'timeout': None,
        'poll_interval': 0.1,
    }
    core_aimap_starred: collections.abc.AsyncIterator[typing.Any] = (
        progressbar._parallel._async.aimap(
            core_add, *core_iterables, **core_async_options
        )
    )
    core_aimap_short_starred: collections.abc.AsyncIterator[typing.Any] = (
        progressbar._parallel.aimap(
            core_add, *core_iterables, **core_async_options
        )
    )
    core_aimap_unordered_starred: collections.abc.AsyncIterator[
        tuple[typing.Any, typing.Any]
    ] = progressbar._parallel._async.aimap_unordered(
        core_add, *core_iterables, **core_async_options
    )
    core_aimap_unordered_short_starred: collections.abc.AsyncIterator[
        tuple[typing.Any, typing.Any]
    ] = progressbar._parallel.aimap_unordered(
        core_add, *core_iterables, **core_async_options
    )
    core_amap_starred: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel._async.amap(
        core_add, *core_iterables, **core_async_options
    )
    core_amap_short_starred: collections.abc.Coroutine[
        typing.Any, typing.Any, list[typing.Any]
    ] = progressbar._parallel.amap(
        core_add, *core_iterables, **core_async_options
    )

    class CoreParallelOptions(typing.TypedDict, total=False):
        """Default keywords that the released `parallel` documents."""

        workers: int | None
        pool: typing.Any
        bar: typing.Any
        on_error: str

    core_parallel_options: CoreParallelOptions = {
        'workers': 2,
        'pool': 'thread',
        'bar': 'plain',
        'on_error': 'raise',
    }
    core_parallel: collections.abc.Callable[
        [collections.abc.Callable[..., typing.Any]],
        progressbar._parallel._decorator.ParallelFunction,
    ] = progressbar._parallel._decorator.parallel(
        workers=2, pool='thread', bar='plain', on_error='raise'
    )
    core_parallel_short: collections.abc.Callable[
        [collections.abc.Callable[..., typing.Any]],
        progressbar._parallel._decorator.ParallelFunction,
    ] = progressbar._parallel.parallel(**core_parallel_options)
    core_parallel_starred: collections.abc.Callable[
        [collections.abc.Callable[..., typing.Any]],
        progressbar._parallel._decorator.ParallelFunction,
    ] = progressbar._parallel._decorator.parallel(**core_parallel_options)
    core_parallel_callback: collections.abc.Callable[
        ...,
        collections.abc.Callable[
            [collections.abc.Callable[..., typing.Any]],
            progressbar._parallel._decorator.ParallelFunction,
        ],
    ] = progressbar._parallel._decorator.parallel
    core_parallel_short_callback: collections.abc.Callable[
        ...,
        collections.abc.Callable[
            [collections.abc.Callable[..., typing.Any]],
            progressbar._parallel._decorator.ParallelFunction,
        ],
    ] = progressbar._parallel.parallel
    core_parallel_square: progressbar._parallel._decorator.ParallelFunction = (
        core_parallel(core_square)
    )

    @progressbar._parallel.parallel(workers=2)
    def core_cube(value: int) -> int:
        """Return the cube, with the batch verbs attached."""
        return value**3

    core_cubes: list[typing.Any] = core_cube.map([1, 2], workers=1)

    class CorePoolOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `Pool`."""

        workers: int | None
        kind: str
        executor: concurrent.futures.Executor | None

    core_pool_options: CorePoolOptions = {
        'workers': None,
        'kind': 'thread',
        'executor': None,
    }
    core_pool: progressbar._parallel._sync.Pool = (
        progressbar._parallel._sync.Pool(
            workers=2, kind='thread', executor=None
        )
    )
    core_pool_short: progressbar._parallel.Pool = progressbar._parallel.Pool(
        2, 'process'
    )
    core_pool_starred: progressbar._parallel._sync.Pool = (
        progressbar._parallel._sync.Pool(**core_pool_options)
    )
    core_pool_short_starred: progressbar._parallel.Pool = (
        progressbar._parallel.Pool(**core_pool_options)
    )
    core_pool_class: type[progressbar._parallel._sync.Pool] = (
        progressbar._parallel.Pool
    )
    core_pool_callback: collections.abc.Callable[
        ..., progressbar._parallel._sync.Pool
    ] = progressbar._parallel._sync.Pool
    core_pool_short_callback: collections.abc.Callable[
        ..., progressbar._parallel.Pool
    ] = progressbar._parallel.Pool

    class CorePool(progressbar._parallel._sync.Pool):
        """A pool under its full spelling, as a base class."""

    class CoreShortPool(progressbar._parallel.Pool):
        """A pool under its short spelling, as a base class."""

    core_pool_entered: progressbar._parallel._sync.Pool
    with progressbar._parallel.Pool(workers=2) as core_pool_entered:
        core_pool_squares: list[typing.Any] = core_pool_entered.map(
            core_square, [1, 2]
        )

    class CoreAsyncPoolOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `AsyncPool`."""

        concurrency: int | None

    core_async_pool_options: CoreAsyncPoolOptions = {'concurrency': None}
    core_async_pool: progressbar._parallel._async.AsyncPool = (
        progressbar._parallel._async.AsyncPool(concurrency=2)
    )
    core_async_pool_short: progressbar._parallel.AsyncPool = (
        progressbar._parallel.AsyncPool(None)
    )
    core_async_pool_starred: progressbar._parallel._async.AsyncPool = (
        progressbar._parallel._async.AsyncPool(**core_async_pool_options)
    )
    core_async_pool_short_starred: progressbar._parallel.AsyncPool = (
        progressbar._parallel.AsyncPool(**core_async_pool_options)
    )
    core_async_pool_class: type[progressbar._parallel._async.AsyncPool] = (
        progressbar._parallel.AsyncPool
    )
    core_async_pool_callback: collections.abc.Callable[
        ..., progressbar._parallel._async.AsyncPool
    ] = progressbar._parallel._async.AsyncPool
    core_async_pool_short_callback: collections.abc.Callable[
        ..., progressbar._parallel.AsyncPool
    ] = progressbar._parallel.AsyncPool

    class CoreAsyncPool(progressbar._parallel._async.AsyncPool):
        """An async pool under its full spelling, as a base class."""

    class CoreShortAsyncPool(progressbar._parallel.AsyncPool):
        """An async pool under its short spelling, as a base class."""

    async def core_use_async_pool() -> list[typing.Any]:
        """Enter an async pool and map over it."""
        entered: progressbar._parallel._async.AsyncPool
        async with progressbar._parallel.AsyncPool(concurrency=2) as entered:
            return await entered.map(core_square, [1, 2])

    class CoreProgressBar(progressbar.bar.ProgressBar):
        """A bar that overrides the listed methods the released way."""

        @property
        def dynamic_messages(self) -> typing.Any:
            """Return the variables under their old name."""
            return super().dynamic_messages

        @dynamic_messages.setter
        def dynamic_messages(self, value: typing.Any) -> None:
            """Store the variables under their old name."""
            self.variables = value

        def increment(
            self, value: float = 1, *args: typing.Any, **kwargs: typing.Any
        ) -> progressbar.bar.ProgressBar:
            """Add the value and return the bar."""
            return super().increment(value, *args, **kwargs)

        def __init__(
            self,
            min_value: float = 0,
            max_value: float
            | type[progressbar.base.UnknownLength]
            | None = None,
            widgets: collections.abc.Sequence[typing.Any] | None = None,
            left_justify: bool = True,
            initial_value: float = 0,
            poll_interval: datetime.timedelta | float | None = None,
            widget_kwargs: dict[str, typing.Any] | None = None,
            custom_len: collections.abc.Callable[[str], int] = len,
            max_error: bool = True,
            prefix: str | None = None,
            suffix: str | None = None,
            variables: dict[str, typing.Any] | None = None,
            min_poll_interval: datetime.timedelta | float | None = None,
            desc: str | None = None,
            total: float | type[progressbar.base.UnknownLength] | None = None,
            unit: str = 'it',
            unit_scale: bool = False,
            postfix: typing.Any = None,
            **kwargs: typing.Any,
        ) -> None:
            """Hand every released parameter to the bar by keyword."""
            super().__init__(
                min_value=min_value,
                max_value=max_value,
                widgets=widgets,
                left_justify=left_justify,
                initial_value=initial_value,
                poll_interval=poll_interval,
                widget_kwargs=widget_kwargs,
                custom_len=custom_len,
                max_error=max_error,
                prefix=prefix,
                suffix=suffix,
                variables=variables,
                min_poll_interval=min_poll_interval,
                desc=desc,
                total=total,
                unit=unit,
                unit_scale=unit_scale,
                postfix=postfix,
                **kwargs,
            )

        def __call__(
            self,
            iterable: collections.abc.Iterable[typing.Any],
            max_value: float
            | type[progressbar.base.UnknownLength]
            | None = None,
        ) -> progressbar.bar.ProgressBar:
            """Wrap the iterable and return the bar."""
            return super().__call__(iterable=iterable, max_value=max_value)

        def __enter__(self) -> progressbar.bar.ProgressBar:
            """Return the bar as its own context manager."""
            return super().__enter__()

        def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_value: BaseException | None,
            traceback: types.TracebackType | None,
        ) -> None:
            """Finish the bar when the block ends."""
            super().__exit__(exc_type, exc_value, traceback)

        def __iadd__(self, value: float) -> progressbar.bar.ProgressBar:
            """Add the value and return the bar."""
            return super().__iadd__(value)

        def __iter__(self) -> collections.abc.Iterator[typing.Any]:
            """Return the iterator over the wrapped items."""
            return super().__iter__()

        def __next__(self) -> typing.Any:
            """Return the next wrapped item."""
            return super().__next__()

        @property
        def currval(self) -> float:
            """Return the value under its old name."""
            return super().currval

        def data(self) -> dict[str, typing.Any]:
            """Return the values the widgets render from."""
            return super().data()

        def default_widgets(self) -> list[typing.Any]:
            """Return the released widgets."""
            return super().default_widgets()

        def finish(self, end: str = '\n', dirty: bool = False) -> None:
            """Finish the bar."""
            super().finish(end=end, dirty=dirty)

        def init(self) -> None:
            """Reset the bar to its starting state."""
            super().init()

        @property
        def percentage(self) -> float | None:
            """Return the percentage, or `None` without a known total."""
            return super().percentage

        def update(
            self,
            value: float | type[progressbar.base.UnknownLength] | None = None,
            force: bool = False,
            **kwargs: typing.Any,
        ) -> None:
            """Update the bar to the value."""
            super().update(value=value, force=force, **kwargs)

    class CoreMultiBar(progressbar.multi.MultiBar):
        """A multibar that overrides the listed methods the released way."""

        @typing.overload
        def setdefault(
            self, key: str, default: progressbar.bar.ProgressBar
        ) -> progressbar.bar.ProgressBar:
            """Insert the default under the key unless a member exists."""

        @typing.overload
        def setdefault(
            self, key: str, default: None = None
        ) -> progressbar.bar.ProgressBar | None:
            """Return the member under the key, or `None` when absent."""

        def setdefault(
            self, key: str, default: progressbar.bar.ProgressBar | None = None
        ) -> progressbar.bar.ProgressBar | None:
            """Return the member under the key, adding the default first."""
            if default is None:
                return super().setdefault(key)
            return super().setdefault(key, default)

        def print(
            self,
            *args: typing.Any,
            end: str = '\n',
            offset: int | None = None,
            flush: bool = True,
            clear: bool = True,
            **kwargs: typing.Any,
        ) -> None:
            """Print above the bars."""
            super().print(
                *args,
                end=end,
                offset=offset,
                flush=flush,
                clear=clear,
                **kwargs,
            )

        def __init__(
            self,
            bars: (
                collections.abc.Mapping[str, progressbar.bar.ProgressBar]
                | collections.abc.Iterable[
                    tuple[str, progressbar.bar.ProgressBar]
                ]
                | None
            ) = None,
            fd: typing.TextIO = sys.stderr,
            prepend_label: bool = True,
            append_label: bool = False,
            label_format: str = '{label:20.20} ',
            initial_format: str | None = '{label:20.20} Not yet started',
            finished_format: str | None = None,
            update_interval: float = 1 / 60.0,
            show_initial: bool = True,
            show_finished: bool = True,
            remove_finished: datetime.timedelta | float = 3600,
            sort_key: str | progressbar.multi.SortKey = 'index',
            sort_reverse: bool = True,
            sort_keyfunc: progressbar.multi.SortKeyFunc | None = None,
            *,
            join_timeout: datetime.timedelta | float | None = None,
            **progressbar_kwargs: typing.Any,
        ) -> None:
            """Hand every released parameter to the multibar by keyword."""
            super().__init__(
                bars=bars,
                fd=fd,
                prepend_label=prepend_label,
                append_label=append_label,
                label_format=label_format,
                initial_format=initial_format,
                finished_format=finished_format,
                update_interval=update_interval,
                show_initial=show_initial,
                show_finished=show_finished,
                remove_finished=remove_finished,
                sort_key=sort_key,
                sort_reverse=sort_reverse,
                sort_keyfunc=sort_keyfunc,
                join_timeout=join_timeout,
                **progressbar_kwargs,
            )

        def __delitem__(self, key: str) -> None:
            """Remove the member under the key."""
            super().__delitem__(key)

        def __enter__(self) -> progressbar.multi.MultiBar:
            """Start rendering and return the multibar."""
            return super().__enter__()

        def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_value: BaseException | None,
            traceback: types.TracebackType | None,
        ) -> bool | None:
            """Stop rendering when the block ends."""
            return super().__exit__(exc_type, exc_value, traceback)

        def __getitem__(self, key: str) -> progressbar.bar.ProgressBar:
            """Return the member under the key, creating it when missing."""
            return super().__getitem__(key)

        def __setitem__(
            self, key: str, bar: progressbar.bar.ProgressBar
        ) -> None:
            """Add the bar under the key."""
            super().__setitem__(key, bar)

        def clear(self) -> None:
            """Remove every member."""
            super().clear()

        def flush(self) -> None:
            """Write the buffered output."""
            super().flush()

        def get_sorted_bars(self) -> list[progressbar.bar.ProgressBar]:
            """Return the members in rendering order."""
            return super().get_sorted_bars()

        def join(self, timeout: float | None = None) -> None:
            """Wait for the render thread."""
            super().join(timeout=timeout)

        def pop(self, key: str, *args: typing.Any) -> typing.Any:
            """Remove the member under the key and return it."""
            return super().pop(key, *args)

        def popitem(self) -> tuple[str, progressbar.bar.ProgressBar]:
            """Remove the newest member and return it with its key."""
            return super().popitem()

        def render(self, flush: bool = True, force: bool = False) -> None:
            """Draw every member."""
            super().render(flush=flush, force=force)

        def run(self, join: bool = True) -> None:
            """Render until every member has finished."""
            super().run(join=join)

        def start(self) -> None:
            """Start the render thread."""
            super().start()

        def stop(self, timeout: float | None = None) -> None:
            """Stop the render thread."""
            super().stop(timeout=timeout)

        def update(
            self, *args: typing.Any, **kwargs: progressbar.bar.ProgressBar
        ) -> None:
            """Add the given members."""
            super().update(*args, **kwargs)

    class CoreExecuteOptions(typing.TypedDict, total=False):
        """The keywords the released sync verbs hand to their run."""

        workers: int | None
        bar: typing.Any
        on_error: str
        chunksize: int | None
        buffersize: int | None
        timeout: float | None
        poll_interval: float
        initializer: collections.abc.Callable[..., None] | None
        initargs: tuple[typing.Any, ...]
        mp_context: typing.Any
        max_tasks_per_child: int | None
        thread_name_prefix: str

    class CoreMapOptions(CoreExecuteOptions, total=False):
        """The same keywords plus the pool that `map` may choose."""

        pool: typing.Any

    core_execute_options: CoreExecuteOptions = {
        'workers': 2,
        'bar': 'plain',
        'on_error': 'raise',
        'chunksize': None,
        'buffersize': None,
        'timeout': None,
        'poll_interval': 0.1,
        'initializer': None,
        'initargs': (),
        'mp_context': None,
        'max_tasks_per_child': None,
        'thread_name_prefix': '',
    }
    core_map_options: CoreMapOptions = {'workers': 2, 'pool': 'thread'}
    core_imap: collections.abc.Generator[typing.Any, None, None] = (
        progressbar._parallel._sync.imap(core_square, [1, 2], workers=2)
    )
    core_imap_starred: collections.abc.Generator[typing.Any, None, None] = (
        progressbar._parallel._sync.imap(
            core_add, *core_iterables, **core_map_options
        )
    )
    core_imap_callback: collections.abc.Callable[
        ..., collections.abc.Generator[typing.Any, None, None]
    ] = progressbar._parallel._sync.imap
    core_imap_short: collections.abc.Generator[typing.Any, None, None] = (
        progressbar._parallel.imap(core_square, [1, 2], workers=2)
    )
    core_imap_short_starred: collections.abc.Generator[
        typing.Any, None, None
    ] = progressbar._parallel.imap(
        core_add, *core_iterables, **core_map_options
    )
    core_imap_short_callback: collections.abc.Callable[
        ..., collections.abc.Generator[typing.Any, None, None]
    ] = progressbar._parallel.imap
    core_imap_unordered: collections.abc.Generator[
        tuple[typing.Any, typing.Any], None, None
    ] = progressbar._parallel._sync.imap_unordered(
        core_square, [1, 2], workers=2
    )
    core_imap_unordered_starred: collections.abc.Generator[
        tuple[typing.Any, typing.Any], None, None
    ] = progressbar._parallel._sync.imap_unordered(
        core_add, *core_iterables, **core_map_options
    )
    core_imap_unordered_callback: collections.abc.Callable[
        ...,
        collections.abc.Generator[tuple[typing.Any, typing.Any], None, None],
    ] = progressbar._parallel._sync.imap_unordered
    core_imap_unordered_short: collections.abc.Generator[
        tuple[typing.Any, typing.Any], None, None
    ] = progressbar._parallel.imap_unordered(core_square, [1, 2], workers=2)
    core_imap_unordered_short_starred: collections.abc.Generator[
        tuple[typing.Any, typing.Any], None, None
    ] = progressbar._parallel.imap_unordered(
        core_add, *core_iterables, **core_map_options
    )
    core_imap_unordered_short_callback: collections.abc.Callable[
        ...,
        collections.abc.Generator[tuple[typing.Any, typing.Any], None, None],
    ] = progressbar._parallel.imap_unordered
    core_map: list[typing.Any] = progressbar._parallel._sync.map(
        core_square, [1, 2], workers=2
    )
    core_map_starred: list[typing.Any] = progressbar._parallel._sync.map(
        core_add, *core_iterables, **core_map_options
    )
    core_map_callback: collections.abc.Callable[..., list[typing.Any]] = (
        progressbar._parallel._sync.map
    )
    core_map_short: list[typing.Any] = progressbar._parallel.map(
        core_square, [1, 2], workers=2
    )
    core_map_short_starred: list[typing.Any] = progressbar._parallel.map(
        core_add, *core_iterables, **core_map_options
    )
    core_map_short_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel.map
    core_process_map: list[typing.Any] = (
        progressbar._parallel._sync.process_map(core_square, [1, 2], workers=2)
    )
    core_process_map_starred: list[typing.Any] = (
        progressbar._parallel._sync.process_map(
            core_add, *core_iterables, **core_execute_options
        )
    )
    core_process_map_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel._sync.process_map
    core_process_map_short: list[typing.Any] = (
        progressbar._parallel.process_map(core_square, [1, 2], workers=2)
    )
    core_process_map_short_starred: list[typing.Any] = (
        progressbar._parallel.process_map(
            core_add, *core_iterables, **core_execute_options
        )
    )
    core_process_map_short_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel.process_map
    core_thread_map: list[typing.Any] = progressbar._parallel._sync.thread_map(
        core_square, [1, 2], workers=2
    )
    core_thread_map_starred: list[typing.Any] = (
        progressbar._parallel._sync.thread_map(
            core_add, *core_iterables, **core_execute_options
        )
    )
    core_thread_map_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel._sync.thread_map
    core_thread_map_short: list[typing.Any] = progressbar._parallel.thread_map(
        core_square, [1, 2], workers=2
    )
    core_thread_map_short_starred: list[typing.Any] = (
        progressbar._parallel.thread_map(
            core_add, *core_iterables, **core_execute_options
        )
    )
    core_thread_map_short_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel.thread_map

    core_starmap_arguments: tuple[
        collections.abc.Callable[..., typing.Any], list[tuple[int, int]]
    ] = (core_add, [(1, 2), (3, 4)])
    core_starmap: list[typing.Any] = progressbar._parallel._sync.starmap(
        core_add, [(1, 2), (3, 4)], workers=2
    )
    core_starmap_starred: list[typing.Any] = (
        progressbar._parallel._sync.starmap(
            *core_starmap_arguments, **core_map_options
        )
    )
    core_starmap_callback: collections.abc.Callable[..., list[typing.Any]] = (
        progressbar._parallel._sync.starmap
    )
    core_starmap_short: list[typing.Any] = progressbar._parallel.starmap(
        core_add, [(1, 2), (3, 4)], workers=2
    )
    core_starmap_short_starred: list[typing.Any] = (
        progressbar._parallel.starmap(
            *core_starmap_arguments, **core_map_options
        )
    )
    core_starmap_short_callback: collections.abc.Callable[
        ..., list[typing.Any]
    ] = progressbar._parallel.starmap

    class CoreAsCompletedOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `as_completed`."""

        timeout: float | None
        bar: typing.Any
        poll_interval: float

    core_as_completed_options: CoreAsCompletedOptions = {
        'timeout': None,
        'bar': 'plain',
        'poll_interval': 0.1,
    }
    core_futures: list[concurrent.futures.Future[typing.Any]] = []
    core_as_completed_arguments: tuple[
        list[concurrent.futures.Future[typing.Any]]
    ] = (core_futures,)
    core_as_completed: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel._sync.as_completed(
        futures=core_futures, timeout=None, bar='plain', poll_interval=0.1
    )
    core_as_completed_positional: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel._sync.as_completed(core_futures, 1.5)
    core_as_completed_starred: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel._sync.as_completed(
        *core_as_completed_arguments, **core_as_completed_options
    )
    core_as_completed_callback: collections.abc.Callable[
        ...,
        collections.abc.Generator[
            concurrent.futures.Future[typing.Any], None, None
        ],
    ] = progressbar._parallel._sync.as_completed
    core_as_completed_short: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel.as_completed(
        futures=core_futures, timeout=None, bar='plain', poll_interval=0.1
    )
    core_as_completed_short_positional: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel.as_completed(core_futures, 1.5)
    core_as_completed_short_starred: collections.abc.Generator[
        concurrent.futures.Future[typing.Any], None, None
    ] = progressbar._parallel.as_completed(
        *core_as_completed_arguments, **core_as_completed_options
    )
    core_as_completed_short_callback: collections.abc.Callable[
        ...,
        collections.abc.Generator[
            concurrent.futures.Future[typing.Any], None, None
        ],
    ] = progressbar._parallel.as_completed

    core_stream: io.StringIO = io.StringIO()
    core_values: tuple[int] = (1,)

    class CoreDefaultFdOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `DefaultFdMixin`."""

        fd: typing.TextIO
        is_terminal: bool | None
        line_breaks: bool | None
        enable_colors: progressbar.env.ColorSupport | None
        line_offset: int

    core_default_fd_options: CoreDefaultFdOptions = {
        'fd': core_stream,
        'is_terminal': None,
        'line_breaks': None,
        'enable_colors': None,
        'line_offset': 0,
    }
    core_default_fd: progressbar.bar.DefaultFdMixin = (
        progressbar.bar.DefaultFdMixin(
            fd=core_stream,
            is_terminal=None,
            line_breaks=None,
            enable_colors=None,
            line_offset=0,
        )
    )
    core_default_fd_positional: progressbar.bar.DefaultFdMixin = (
        progressbar.bar.DefaultFdMixin(
            sys.stderr, True, False, progressbar.env.ColorSupport.XTERM, 1
        )
    )
    core_default_fd_starred: progressbar.bar.DefaultFdMixin = (
        progressbar.bar.DefaultFdMixin(**core_default_fd_options)
    )
    core_default_fd_class: type[progressbar.bar.DefaultFdMixin] = (
        progressbar.bar.DefaultFdMixin
    )
    core_default_fd_callback: collections.abc.Callable[
        ..., progressbar.bar.DefaultFdMixin
    ] = progressbar.bar.DefaultFdMixin
    core_enable_colors: progressbar.env.ColorSupport = (
        progressbar.bar.DefaultFdMixin.enable_colors
    )
    core_enable_colors_instance: progressbar.env.ColorSupport = (
        core_default_fd.enable_colors
    )
    core_color_support: progressbar.env.ColorSupport = (
        progressbar.env.COLOR_SUPPORT
    )
    core_default_fd.update()
    core_default_fd.update(1, force=True)
    core_default_fd.update(*core_values)
    core_default_fd.finish()
    core_default_fd.finish('\n')
    core_default_fd.finish(*core_values)
    core_default_fd_update: collections.abc.Callable[..., None] = (
        core_default_fd.update
    )
    core_default_fd_finish: collections.abc.Callable[..., None] = (
        core_default_fd.finish
    )
    core_default_fd_update_unbound: collections.abc.Callable[..., None] = (
        progressbar.bar.DefaultFdMixin.update
    )
    core_default_fd_finish_unbound: collections.abc.Callable[..., None] = (
        progressbar.bar.DefaultFdMixin.finish
    )

    class CoreDefaultFd(progressbar.bar.DefaultFdMixin):
        """A mixin that overrides the listed methods the released way."""

        def __init__(
            self,
            fd: typing.TextIO = sys.stderr,
            is_terminal: bool | None = None,
            line_breaks: bool | None = None,
            enable_colors: progressbar.env.ColorSupport | None = None,
            line_offset: int = 0,
            **kwargs: typing.Any,
        ) -> None:
            """Hand every released parameter to the mixin by keyword."""
            super().__init__(
                fd=fd,
                is_terminal=is_terminal,
                line_breaks=line_breaks,
                enable_colors=enable_colors,
                line_offset=line_offset,
                **kwargs,
            )

        def finish(self, *args: typing.Any, **kwargs: typing.Any) -> None:
            """Finish through the mixin."""
            super().finish(*args, **kwargs)

        def update(self, *args: typing.Any, **kwargs: typing.Any) -> None:
            """Update through the mixin."""
            super().update(*args, **kwargs)

    core_default_fd_sub: CoreDefaultFd = CoreDefaultFd(
        fd=core_stream, enable_colors=progressbar.env.ColorSupport.NONE
    )

    class CoreStdRedirectUpdateOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `StdRedirectMixin.update`."""

        value: float | None

    core_std_redirect_update_options: CoreStdRedirectUpdateOptions = {
        'value': None
    }
    core_std_redirect: progressbar.bar.StdRedirectMixin = (
        progressbar.bar.StdRedirectMixin(
            redirect_stderr=False,
            redirect_stdout=False,
            redirect_blank_line=False,
            fd=core_stream,
        )
    )
    core_std_redirect_class: type[progressbar.bar.StdRedirectMixin] = (
        progressbar.bar.StdRedirectMixin
    )
    core_std_redirect_callback: collections.abc.Callable[
        ..., progressbar.bar.StdRedirectMixin
    ] = progressbar.bar.StdRedirectMixin
    core_std_redirect.update()
    core_std_redirect.update(value=None)
    core_std_redirect.update(value=1.5)
    core_std_redirect.update(*core_values)
    core_std_redirect.update(**core_std_redirect_update_options)
    core_std_redirect_update: collections.abc.Callable[
        [float | None], None
    ] = core_std_redirect.update
    core_std_redirect_update_bare: collections.abc.Callable[[], None] = (
        core_std_redirect.update
    )

    class CoreStdRedirect(progressbar.bar.StdRedirectMixin):
        """A redirecting mixin that overrides `update` the released way."""

        def update(
            self,
            value: float | type[progressbar.base.UnknownLength] | None = None,
        ) -> None:
            """Update through the mixin, which takes a number or `None`."""
            if isinstance(value, (int, float)) or value is None:
                super().update(value=value)

    core_data_transfer: progressbar.bar.DataTransferBar = (
        progressbar.bar.DataTransferBar(max_value=1024, fd=core_stream)
    )
    core_data_transfer_class: type[progressbar.bar.DataTransferBar] = (
        progressbar.bar.DataTransferBar
    )
    core_data_transfer_callback: collections.abc.Callable[
        ..., progressbar.bar.DataTransferBar
    ] = progressbar.bar.DataTransferBar
    core_data_transfer_widgets: list[typing.Any] = (
        core_data_transfer.default_widgets()
    )
    core_data_transfer_default_widgets: collections.abc.Callable[
        [], list[typing.Any]
    ] = core_data_transfer.default_widgets
    core_data_transfer_unbound: collections.abc.Callable[
        [progressbar.bar.DataTransferBar], list[typing.Any]
    ] = progressbar.bar.DataTransferBar.default_widgets

    class CoreDataTransferBar(progressbar.bar.DataTransferBar):
        """A transfer bar that overrides `default_widgets`."""

        def default_widgets(self) -> list[typing.Any]:
            """Return the released widgets."""
            return super().default_widgets()

    core_null: progressbar.bar.NullBar = progressbar.bar.NullBar(
        max_value=10, fd=core_stream
    )
    core_null_class: type[progressbar.bar.NullBar] = progressbar.bar.NullBar
    core_null_callback: collections.abc.Callable[
        ..., progressbar.bar.NullBar
    ] = progressbar.bar.NullBar
    core_null_started: progressbar.bar.ProgressBar = core_null.start()
    core_null_started_at: progressbar.bar.ProgressBar = core_null.start(
        10, init=True
    )
    core_null_started_starred: progressbar.bar.ProgressBar = core_null.start(
        *core_values
    )
    core_null_updated: progressbar.bar.ProgressBar = core_null.update()
    core_null_updated_to: progressbar.bar.ProgressBar = core_null.update(
        1, force=True
    )
    core_null_updated_starred: progressbar.bar.ProgressBar = core_null.update(
        *core_values
    )
    core_null_finished: progressbar.bar.ProgressBar = core_null.finish()
    core_null_finished_dirty: progressbar.bar.ProgressBar = core_null.finish(
        end='\n', dirty=True
    )
    core_null_start: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = core_null.start
    core_null_update: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = core_null.update
    core_null_finish: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = core_null.finish

    class CoreNullBar(progressbar.bar.NullBar):
        """A null bar, as a base class."""

    def core_length(value: str) -> int:
        """Return the length of the text, as a `custom_len`."""
        return len(value)

    class CoreBarOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `ProgressBar`."""

        min_value: float
        max_value: float | type[progressbar.base.UnknownLength] | None
        widgets: collections.abc.Sequence[typing.Any] | None
        left_justify: bool
        initial_value: float
        poll_interval: datetime.timedelta | float | None
        widget_kwargs: dict[str, typing.Any] | None
        custom_len: collections.abc.Callable[[str], int]
        max_error: bool
        prefix: str | None
        suffix: str | None
        variables: dict[str, typing.Any] | None
        min_poll_interval: datetime.timedelta | float | None
        desc: str | None
        total: float | type[progressbar.base.UnknownLength] | None
        unit: str
        unit_scale: bool
        postfix: typing.Any

    core_bar_options: CoreBarOptions = {
        'min_value': 0,
        'max_value': 10,
        'widgets': None,
        'left_justify': True,
        'initial_value': 0,
        'poll_interval': None,
        'widget_kwargs': None,
        'custom_len': core_length,
        'max_error': True,
        'prefix': None,
        'suffix': None,
        'variables': None,
        'min_poll_interval': None,
        'desc': None,
        'total': None,
        'unit': 'it',
        'unit_scale': False,
        'postfix': None,
    }
    core_bar: progressbar.bar.ProgressBar = progressbar.bar.ProgressBar(
        min_value=0,
        max_value=10,
        widgets=None,
        left_justify=True,
        initial_value=0,
        poll_interval=None,
        widget_kwargs=None,
        custom_len=core_length,
        max_error=True,
        prefix=None,
        suffix=None,
        variables=None,
        min_poll_interval=None,
        desc=None,
        total=None,
        unit='it',
        unit_scale=False,
        postfix=None,
        fd=core_stream,
    )
    core_bar_unknown: progressbar.bar.ProgressBar = (
        progressbar.bar.ProgressBar(
            max_value=progressbar.base.UnknownLength,
            widgets=['Spam: ', 'eggs'],
            poll_interval=datetime.timedelta(seconds=1),
            widget_kwargs={'marker': '='},
            prefix='spam ',
            suffix=' eggs',
            variables={'spam': 1},
            min_poll_interval=0.1,
            desc='Loading',
            total=progressbar.base.UnknownLength,
            postfix={'eggs': 2},
        )
    )
    core_bar_positional: progressbar.bar.ProgressBar = (
        progressbar.bar.ProgressBar(0, 10, None, True, 0, 0.5)
    )
    core_bar_starred: progressbar.bar.ProgressBar = (
        progressbar.bar.ProgressBar(**core_bar_options)
    )
    core_bar_class: type[progressbar.bar.ProgressBar] = (
        progressbar.bar.ProgressBar
    )
    core_bar_callback: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar
    core_bar_sub: CoreProgressBar = CoreProgressBar(min_value=0, max_value=10)

    class CoreBarCallOptions(typing.TypedDict, total=False):
        """The released optional parameter of `ProgressBar.__call__`."""

        max_value: float | type[progressbar.base.UnknownLength] | None

    core_bar_call_options: CoreBarCallOptions = {'max_value': None}
    core_bar_wrapped: progressbar.bar.ProgressBar = core_bar(
        iterable=[1, 2], max_value=None
    )
    core_bar_wrapped_unknown: progressbar.bar.ProgressBar = core_bar.__call__(
        iterable=iter([1, 2]), max_value=progressbar.base.UnknownLength
    )
    core_bar_wrapped_positional: progressbar.bar.ProgressBar = core_bar(
        [1, 2], 2
    )
    core_bar_wrapped_starred: progressbar.bar.ProgressBar = core_bar(
        [1, 2], **core_bar_call_options
    )
    core_bar_call: collections.abc.Callable[
        [collections.abc.Iterable[typing.Any]], progressbar.bar.ProgressBar
    ] = core_bar
    core_bar_call_method: collections.abc.Callable[
        [collections.abc.Iterable[typing.Any], float | None],
        progressbar.bar.ProgressBar,
    ] = core_bar.__call__

    core_bar_entered: progressbar.bar.ProgressBar
    with progressbar.bar.ProgressBar(max_value=10) as core_bar_entered:
        core_bar_entered.update(1)
    core_bar_entered_directly: progressbar.bar.ProgressBar = (
        core_bar.__enter__()
    )
    core_bar_enter: collections.abc.Callable[
        [], progressbar.bar.ProgressBar
    ] = core_bar.__enter__

    core_exit_arguments: tuple[None, None, None] = (None, None, None)
    core_bar.__exit__(None, None, None)
    core_bar.__exit__(*core_exit_arguments)
    core_bar_exit: collections.abc.Callable[
        [
            type[BaseException] | None,
            BaseException | None,
            types.TracebackType | None,
        ],
        None,
    ] = core_bar.__exit__

    core_bar += 1
    core_bar += 0.5
    core_bar_added: progressbar.bar.ProgressBar = core_bar.__iadd__(1)
    core_bar_iadd: collections.abc.Callable[
        [float], progressbar.bar.ProgressBar
    ] = core_bar.__iadd__

    core_bar_iterator: collections.abc.Iterator[typing.Any] = iter(core_bar)
    core_bar_iterator_directly: collections.abc.Iterator[typing.Any] = (
        core_bar.__iter__()
    )
    core_bar_items: list[typing.Any] = list(core_bar([1, 2]))
    core_bar_item: object
    for core_bar_item in core_bar([1, 2]):
        core_stream.write(str(core_bar_item))
    core_bar_iter: collections.abc.Callable[
        [], collections.abc.Iterator[typing.Any]
    ] = core_bar.__iter__

    core_bar_next: object = next(core_bar)
    core_bar_next_number: int = next(core_bar)
    core_bar_next_directly: object = core_bar.__next__()
    core_bar_next_callback: collections.abc.Callable[[], object] = (
        core_bar.__next__
    )

    core_bar_currval: float = core_bar.currval
    core_bar_percentage: float | None = core_bar.percentage
    core_bar_messages: object = core_bar.dynamic_messages
    core_bar_messages_mapping: collections.abc.Mapping[str, typing.Any] = (
        core_bar.dynamic_messages
    )
    core_bar.dynamic_messages = {'spam': 1}
    core_bar_sub_currval: float = core_bar_sub.currval
    core_bar_sub_percentage: float | None = core_bar_sub.percentage
    core_bar_sub_messages: object = core_bar_sub.dynamic_messages
    core_bar_sub.dynamic_messages = {'eggs': 2}

    core_bar_data: dict[str, typing.Any] = core_bar.data()
    core_bar_data_callback: collections.abc.Callable[
        [], dict[str, typing.Any]
    ] = core_bar.data
    core_bar_widgets: list[typing.Any] = core_bar.default_widgets()
    core_bar_default_widgets: collections.abc.Callable[
        [], list[typing.Any]
    ] = core_bar.default_widgets

    class CoreBarFinishOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `ProgressBar.finish`."""

        end: str
        dirty: bool

    core_bar_finish_options: CoreBarFinishOptions = {
        'end': '\n',
        'dirty': False,
    }
    core_bar.finish()
    core_bar.finish(end='\n', dirty=True)
    core_bar.finish('', True)
    core_bar.finish(**core_bar_finish_options)
    core_bar_finish: collections.abc.Callable[[str, bool], None] = (
        core_bar.finish
    )
    core_bar_finish_bare: collections.abc.Callable[[], None] = core_bar.finish

    class CoreBarIncrementOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `ProgressBar.increment`."""

        value: float

    core_bar_increment_options: CoreBarIncrementOptions = {'value': 1}
    core_bar_incremented: progressbar.bar.ProgressBar = core_bar.increment()
    core_bar_incremented_by: progressbar.bar.ProgressBar = core_bar.increment(
        value=2.5
    )
    core_bar_incremented_forced: progressbar.bar.ProgressBar = (
        core_bar.increment(2, force=True)
    )
    core_bar_incremented_starred: progressbar.bar.ProgressBar = (
        core_bar.increment(**core_bar_increment_options)
    )
    core_bar_increment: collections.abc.Callable[
        [float], progressbar.bar.ProgressBar
    ] = core_bar.increment

    core_bar.init()
    core_bar_init: collections.abc.Callable[[], None] = core_bar.init

    class CoreBarStartOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `ProgressBar.start`."""

        max_value: float | None
        init: bool

    core_bar_start_options: CoreBarStartOptions = {
        'max_value': None,
        'init': True,
    }
    core_bar_started: progressbar.bar.ProgressBar = core_bar.start()
    core_bar_started_at: progressbar.bar.ProgressBar = core_bar.start(
        max_value=10, init=False
    )
    core_bar_started_positional: progressbar.bar.ProgressBar = core_bar.start(
        10, True
    )
    core_bar_started_starred: progressbar.bar.ProgressBar = core_bar.start(
        **core_bar_start_options
    )
    core_bar_start: collections.abc.Callable[
        [float | None, bool], progressbar.bar.ProgressBar
    ] = core_bar.start

    class CoreBarUpdateOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `ProgressBar.update`."""

        value: float | type[progressbar.base.UnknownLength] | None
        force: bool

    core_bar_update_options: CoreBarUpdateOptions = {
        'value': None,
        'force': False,
    }
    core_bar.update()
    core_bar.update(value=None, force=False)
    core_bar.update(value=progressbar.base.UnknownLength)
    core_bar.update(5, True)
    core_bar.update(5, spam=1)
    core_bar.update(**core_bar_update_options)
    core_bar_update: collections.abc.Callable[[float | None, bool], None] = (
        core_bar.update
    )
    core_bar_update_bare: collections.abc.Callable[[], None] = core_bar.update

    core_ansi_term_re: re.Pattern[str] = progressbar.env.ANSI_TERM_RE
    core_ansi_term_match: re.Match[str] | None = (
        progressbar.env.ANSI_TERM_RE.match('xterm')
    )

    core_colors: progressbar.env.ColorSupport = (
        progressbar.env.ColorSupport.XTERM_256
    )
    core_colors_all: tuple[progressbar.env.ColorSupport, ...] = (
        progressbar.env.ColorSupport.NONE,
        progressbar.env.ColorSupport.XTERM,
        progressbar.env.ColorSupport.XTERM_256,
        progressbar.env.ColorSupport.XTERM_TRUECOLOR,
        progressbar.env.ColorSupport.WINDOWS,
    )
    core_colors_by_value: progressbar.env.ColorSupport = (
        progressbar.env.ColorSupport(16)
    )
    core_colors_number: int = progressbar.env.ColorSupport.XTERM_TRUECOLOR
    core_colors_compared: bool = (
        progressbar.env.ColorSupport.XTERM
        >= progressbar.env.ColorSupport.WINDOWS
    )
    core_colors_class: type[progressbar.env.ColorSupport] = (
        progressbar.env.ColorSupport
    )
    core_colors_from_env: progressbar.env.ColorSupport = (
        progressbar.env.ColorSupport.from_env()
    )
    core_from_env: collections.abc.Callable[
        [], progressbar.env.ColorSupport
    ] = progressbar.env.ColorSupport.from_env

    class CoreTerminalOptions(typing.TypedDict, total=False):
        """The released optional parameter of the terminal checks."""

        is_terminal: bool | None

    core_terminal_options: CoreTerminalOptions = {'is_terminal': None}
    core_is_ansi: bool | None = progressbar.env.is_ansi_terminal(
        fd=core_stream, is_terminal=None
    )
    core_is_ansi_positional: bool | None = progressbar.env.is_ansi_terminal(
        sys.stderr, True
    )
    core_is_ansi_starred: bool | None = progressbar.env.is_ansi_terminal(
        core_stream, **core_terminal_options
    )
    core_is_ansi_callback: collections.abc.Callable[
        [typing.IO[typing.Any], bool | None], bool | None
    ] = progressbar.env.is_ansi_terminal
    core_is_ansi_bare: collections.abc.Callable[
        [typing.IO[str]], bool | None
    ] = progressbar.env.is_ansi_terminal
    core_is_terminal: bool | None = progressbar.env.is_terminal(
        fd=core_stream, is_terminal=None
    )
    core_is_terminal_positional: bool | None = progressbar.env.is_terminal(
        sys.stderr, False
    )
    core_is_terminal_starred: bool | None = progressbar.env.is_terminal(
        core_stream, **core_terminal_options
    )
    core_is_terminal_callback: collections.abc.Callable[
        [typing.IO[typing.Any], bool | None], bool | None
    ] = progressbar.env.is_terminal
    core_is_terminal_bare: collections.abc.Callable[
        [typing.IO[str]], bool | None
    ] = progressbar.env.is_terminal

    core_fast: progressbar.fast.FastProgressBar = (
        progressbar.fast.FastProgressBar(
            min_value=0,
            max_value=10,
            prefix='spam ',
            suffix=' eggs',
            fd=core_stream,
        )
    )
    core_fast_starred: progressbar.fast.FastProgressBar = (
        progressbar.fast.FastProgressBar(**core_bar_options)
    )
    core_fast_as_bar: progressbar.bar.ProgressBar = core_fast
    core_fast_class: type[progressbar.fast.FastProgressBar] = (
        progressbar.fast.FastProgressBar
    )
    core_fast_callback: collections.abc.Callable[
        ..., progressbar.fast.FastProgressBar
    ] = progressbar.fast.FastProgressBar

    class CoreFastProgressBar(progressbar.fast.FastProgressBar):
        """A fast bar, as a base class."""

    def core_sort_by_value(progress: progressbar.bar.ProgressBar) -> float:
        """Return the value of the bar, as a sort key."""
        return progress.value

    CoreSortKeyFunc: typing.TypeAlias = progressbar.multi.SortKeyFunc
    core_sort_keyfunc: progressbar.multi.SortKeyFunc = core_sort_by_value
    core_sort_keyfunc_aliased: CoreSortKeyFunc = core_sort_by_value
    core_sorted_bars: list[progressbar.bar.ProgressBar] = sorted(
        [core_bar, core_bar_unknown], key=core_sort_keyfunc
    )

    class CoreShortcutOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `shortcuts.progressbar`."""

        min_value: float
        max_value: float | type[progressbar.base.UnknownLength] | None
        widgets: (
            collections.abc.Sequence[progressbar.widgets.WidgetBase | str]
            | None
        )
        prefix: str | None
        suffix: str | None
        fast: bool | None
        desc: str | None
        total: float | type[progressbar.base.UnknownLength] | None
        unit: str
        unit_scale: bool
        postfix: typing.Any

    core_shortcut_options: CoreShortcutOptions = {
        'min_value': 0,
        'max_value': None,
        'widgets': None,
        'prefix': None,
        'suffix': None,
        'fast': None,
        'desc': None,
        'total': None,
        'unit': 'it',
        'unit_scale': False,
        'postfix': None,
    }
    core_shortcut: collections.abc.Iterator[int] = (
        progressbar.shortcuts.progressbar(
            iterator=[1, 2],
            min_value=0,
            max_value=None,
            widgets=None,
            prefix=None,
            suffix=None,
            fast=None,
            desc=None,
            total=None,
            unit='it',
            unit_scale=False,
            postfix=None,
        )
    )
    core_shortcut_texts: collections.abc.Iterator[str] = (
        progressbar.shortcuts.progressbar(
            ['spam', 'eggs'],
            0,
            progressbar.base.UnknownLength,
            ['Spam: '],
            'spam ',
            ' eggs',
            False,
            'Loading',
            2,
            'B',
            True,
            {'eggs': 2},
        )
    )
    core_shortcut_starred: collections.abc.Iterator[int] = (
        progressbar.shortcuts.progressbar(range(3), **core_shortcut_options)
    )
    core_shortcut_callback: collections.abc.Callable[
        ..., collections.abc.Iterator[typing.Any]
    ] = progressbar.shortcuts.progressbar
    core_shortcut_exact: collections.abc.Callable[
        [collections.abc.Iterable[int]], collections.abc.Iterator[int]
    ] = progressbar.shortcuts.progressbar
    core_shortcut_mapped: list[collections.abc.Iterator[int]] = list(
        map(progressbar.shortcuts.progressbar, [[1], [2]])
    )

    class CoreMultiBarOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `MultiBar`."""

        bars: (
            collections.abc.Mapping[str, progressbar.bar.ProgressBar]
            | collections.abc.Iterable[tuple[str, progressbar.bar.ProgressBar]]
            | None
        )
        fd: typing.TextIO
        prepend_label: bool
        append_label: bool
        label_format: str
        initial_format: str | None
        finished_format: str | None
        update_interval: float
        show_initial: bool
        show_finished: bool
        remove_finished: datetime.timedelta | float
        sort_key: str | progressbar.multi.SortKey
        sort_reverse: bool
        sort_keyfunc: progressbar.multi.SortKeyFunc | None
        join_timeout: datetime.timedelta | float | None

    core_multi_options: CoreMultiBarOptions = {
        'bars': None,
        'fd': core_stream,
        'prepend_label': True,
        'append_label': False,
        'label_format': '{label:20.20} ',
        'initial_format': None,
        'finished_format': None,
        'update_interval': 0.1,
        'show_initial': True,
        'show_finished': True,
        'remove_finished': 3600,
        'sort_key': 'index',
        'sort_reverse': True,
        'sort_keyfunc': None,
        'join_timeout': None,
    }
    core_multi: progressbar.multi.MultiBar = progressbar.multi.MultiBar(
        bars=None,
        fd=core_stream,
        prepend_label=True,
        append_label=False,
        label_format='{label:20.20} ',
        initial_format='{label:20.20} Not yet started',
        finished_format=None,
        update_interval=1 / 60.0,
        show_initial=True,
        show_finished=True,
        remove_finished=datetime.timedelta(seconds=3600),
        sort_key=progressbar.multi.SortKey.CREATED,
        sort_reverse=True,
        sort_keyfunc=None,
        join_timeout=None,
    )
    core_multi_mapping: progressbar.multi.MultiBar = (
        progressbar.multi.MultiBar(
            bars={'spam': core_bar},
            remove_finished=1.5,
            sort_key='value',
            sort_keyfunc=core_sort_by_value,
            join_timeout=datetime.timedelta(seconds=1),
            max_value=10,
        )
    )
    core_multi_pairs: progressbar.multi.MultiBar = progressbar.multi.MultiBar(
        [('spam', core_bar)], sys.stderr, True, False, '{label} ', None, None
    )
    core_multi_starred: progressbar.multi.MultiBar = (
        progressbar.multi.MultiBar(**core_multi_options)
    )
    core_multi_class: type[progressbar.multi.MultiBar] = (
        progressbar.multi.MultiBar
    )
    core_multi_callback: collections.abc.Callable[
        ..., progressbar.multi.MultiBar
    ] = progressbar.multi.MultiBar
    core_multi_as_dict: dict[str, progressbar.bar.ProgressBar] = core_multi
    core_multi_sub: CoreMultiBar = CoreMultiBar(fd=core_stream, join_timeout=1)

    core_multi['spam'] = core_bar
    core_multi.__setitem__('eggs', core_bar_unknown)
    core_multi_setitem: collections.abc.Callable[
        [str, progressbar.bar.ProgressBar], None
    ] = core_multi.__setitem__

    core_multi_member: progressbar.bar.ProgressBar = core_multi['spam']
    core_multi_member_directly: progressbar.bar.ProgressBar = (
        core_multi.__getitem__('eggs')
    )
    core_multi_getitem: collections.abc.Callable[
        [str], progressbar.bar.ProgressBar
    ] = core_multi.__getitem__

    del core_multi['spam']
    core_multi.__delitem__('eggs')
    core_multi_delitem: collections.abc.Callable[[str], None] = (
        core_multi.__delitem__
    )

    core_multi |= {'spam': core_bar}
    core_multi |= [('eggs', core_bar_unknown)]
    core_multi_merged: progressbar.multi.MultiBar = core_multi.__ior__(
        {'spam': core_bar}
    )
    core_multi_ior: collections.abc.Callable[
        [dict[str, progressbar.bar.ProgressBar]], progressbar.multi.MultiBar
    ] = core_multi.__ior__

    core_multi_entered: progressbar.multi.MultiBar
    with progressbar.multi.MultiBar(fd=core_stream) as core_multi_entered:
        core_multi_entered['spam'] = core_bar
    core_multi_entered_directly: progressbar.multi.MultiBar = (
        core_multi.__enter__()
    )
    core_multi_enter: collections.abc.Callable[
        [], progressbar.multi.MultiBar
    ] = core_multi.__enter__
    core_multi_exited: bool | None = core_multi.__exit__(None, None, None)
    core_multi_exited_starred: bool | None = core_multi.__exit__(
        *core_exit_arguments
    )
    core_multi_exit: collections.abc.Callable[
        [
            type[BaseException] | None,
            BaseException | None,
            types.TracebackType | None,
        ],
        bool | None,
    ] = core_multi.__exit__

    core_multi.clear()
    core_multi_clear: collections.abc.Callable[[], None] = core_multi.clear
    core_multi.flush()
    core_multi_flush: collections.abc.Callable[[], None] = core_multi.flush
    core_multi.start()
    core_multi_start: collections.abc.Callable[[], None] = core_multi.start

    core_multi_sorted: list[progressbar.bar.ProgressBar] = (
        core_multi.get_sorted_bars()
    )
    core_multi_get_sorted_bars: collections.abc.Callable[
        [], list[progressbar.bar.ProgressBar]
    ] = core_multi.get_sorted_bars

    class CoreTimeoutOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `join` and `stop`."""

        timeout: float | None

    core_timeout_options: CoreTimeoutOptions = {'timeout': None}
    core_multi.join()
    core_multi.join(timeout=None)
    core_multi.join(1.5)
    core_multi.join(**core_timeout_options)
    core_multi_join: collections.abc.Callable[[float | None], None] = (
        core_multi.join
    )
    core_multi_join_bare: collections.abc.Callable[[], None] = core_multi.join
    core_multi.stop()
    core_multi.stop(timeout=None)
    core_multi.stop(1.5)
    core_multi.stop(**core_timeout_options)
    core_multi_stop: collections.abc.Callable[[float | None], None] = (
        core_multi.stop
    )
    core_multi_stop_bare: collections.abc.Callable[[], None] = core_multi.stop

    core_pop_arguments: tuple[str, None] = ('spam', None)
    core_multi_popped: object = core_multi.pop('spam')
    core_multi_popped_bar: progressbar.bar.ProgressBar = core_multi.pop('spam')
    core_multi_popped_or_none: progressbar.bar.ProgressBar | None = (
        core_multi.pop('spam', None)
    )
    core_multi_popped_keyword: object = core_multi.pop(key='spam')
    core_multi_popped_default: object = core_multi.pop('spam', None)
    core_multi_popped_starred: object = core_multi.pop(*core_pop_arguments)
    core_multi_pop: collections.abc.Callable[[str], object] = core_multi.pop
    core_multi_popped_item: tuple[str, progressbar.bar.ProgressBar] = (
        core_multi.popitem()
    )
    core_multi_popitem: collections.abc.Callable[
        [], tuple[str, progressbar.bar.ProgressBar]
    ] = core_multi.popitem

    class CoreMultiPrintOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `MultiBar.print`."""

        end: str
        offset: int | None
        flush: bool
        clear: bool

    core_multi_print_options: CoreMultiPrintOptions = {
        'end': '\n',
        'offset': None,
        'flush': True,
        'clear': True,
    }
    core_print_arguments: tuple[str, str] = ('spam', 'eggs')
    core_multi.print()
    core_multi.print(
        'spam', 'eggs', end='\n', offset=None, flush=True, clear=True
    )
    core_multi.print('spam', offset=2, flush=False, clear=False)
    core_multi.print(*core_print_arguments, **core_multi_print_options)
    core_multi_print: collections.abc.Callable[..., None] = core_multi.print

    class CoreMultiRenderOptions(typing.TypedDict, total=False):
        """The released keyword parameters of `MultiBar.render`."""

        flush: bool
        force: bool

    core_multi_render_options: CoreMultiRenderOptions = {
        'flush': True,
        'force': False,
    }
    core_multi.render()
    core_multi.render(flush=True, force=False)
    core_multi.render(False, True)
    core_multi.render(**core_multi_render_options)
    core_multi_render: collections.abc.Callable[[bool, bool], None] = (
        core_multi.render
    )
    core_multi_render_bare: collections.abc.Callable[[], None] = (
        core_multi.render
    )

    class CoreMultiRunOptions(typing.TypedDict, total=False):
        """The released keyword parameter of `MultiBar.run`."""

        join: bool

    core_multi_run_options: CoreMultiRunOptions = {'join': True}
    core_multi.run()
    core_multi.run(join=False)
    core_multi.run(True)
    core_multi.run(**core_multi_run_options)
    core_multi_run: collections.abc.Callable[[bool], None] = core_multi.run
    core_multi_run_bare: collections.abc.Callable[[], None] = core_multi.run

    core_multi_default: progressbar.bar.ProgressBar = core_multi.setdefault(
        'spam', core_bar
    )
    core_multi_default_keyword: progressbar.bar.ProgressBar = (
        core_multi.setdefault(key='spam', default=core_bar)
    )
    core_multi_default_missing: progressbar.bar.ProgressBar | None = (
        core_multi.setdefault('spam')
    )
    core_multi_default_none: progressbar.bar.ProgressBar | None = (
        core_multi.setdefault(key='spam', default=None)
    )
    core_multi_setdefault: collections.abc.Callable[
        [str, progressbar.bar.ProgressBar], progressbar.bar.ProgressBar
    ] = core_multi.setdefault
    core_multi_setdefault_bare: collections.abc.Callable[
        [str], progressbar.bar.ProgressBar | None
    ] = core_multi.setdefault

    core_multi_update_members: dict[str, progressbar.bar.ProgressBar] = {
        'spam': core_bar,
        'eggs': core_bar_unknown,
    }
    core_multi_update_arguments: tuple[
        dict[str, progressbar.bar.ProgressBar]
    ] = ({'spam': core_bar},)
    core_multi.update()
    core_multi.update({'spam': core_bar})
    core_multi.update([('eggs', core_bar_unknown)])
    core_multi.update(spam=core_bar, eggs=core_bar_unknown)
    core_multi.update(
        *core_multi_update_arguments, **core_multi_update_members
    )
    core_multi_update: collections.abc.Callable[..., None] = core_multi.update

    core_unbound_default_fd_init: collections.abc.Callable[..., None] = (
        progressbar.bar.DefaultFdMixin.__init__
    )
    core_unbound_null_finish: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = progressbar.bar.NullBar.finish
    core_unbound_null_start: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = progressbar.bar.NullBar.start
    core_unbound_null_update: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = progressbar.bar.NullBar.update
    core_unbound_bar_call: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar.__call__
    core_unbound_bar_enter: collections.abc.Callable[
        [progressbar.bar.ProgressBar], progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar.__enter__
    core_unbound_bar_exit: collections.abc.Callable[..., None] = (
        progressbar.bar.ProgressBar.__exit__
    )
    core_unbound_bar_iadd: collections.abc.Callable[
        [progressbar.bar.ProgressBar, float], progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar.__iadd__
    core_unbound_bar_constructor: collections.abc.Callable[..., None] = (
        progressbar.bar.ProgressBar.__init__
    )
    core_unbound_bar_iter: collections.abc.Callable[
        [progressbar.bar.ProgressBar], collections.abc.Iterator[typing.Any]
    ] = progressbar.bar.ProgressBar.__iter__
    core_unbound_bar_next: collections.abc.Callable[
        [progressbar.bar.ProgressBar], object
    ] = progressbar.bar.ProgressBar.__next__
    core_unbound_bar_currval: object = progressbar.bar.ProgressBar.currval
    core_unbound_bar_data: collections.abc.Callable[
        [progressbar.bar.ProgressBar], dict[str, typing.Any]
    ] = progressbar.bar.ProgressBar.data
    core_unbound_bar_default_widgets: collections.abc.Callable[
        [progressbar.bar.ProgressBar], list[typing.Any]
    ] = progressbar.bar.ProgressBar.default_widgets
    core_unbound_bar_dynamic_messages: object = (
        progressbar.bar.ProgressBar.dynamic_messages
    )
    core_unbound_bar_finish: collections.abc.Callable[
        [progressbar.bar.ProgressBar], None
    ] = progressbar.bar.ProgressBar.finish
    core_unbound_bar_increment: collections.abc.Callable[
        [progressbar.bar.ProgressBar], progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar.increment
    core_unbound_bar_init: collections.abc.Callable[
        [progressbar.bar.ProgressBar], None
    ] = progressbar.bar.ProgressBar.init
    core_unbound_bar_percentage: object = (
        progressbar.bar.ProgressBar.percentage
    )
    core_unbound_bar_start: collections.abc.Callable[
        [progressbar.bar.ProgressBar], progressbar.bar.ProgressBar
    ] = progressbar.bar.ProgressBar.start
    core_unbound_bar_update: collections.abc.Callable[
        [progressbar.bar.ProgressBar], None
    ] = progressbar.bar.ProgressBar.update
    core_unbound_std_redirect_update: collections.abc.Callable[
        [progressbar.bar.StdRedirectMixin], None
    ] = progressbar.bar.StdRedirectMixin.update
    core_unbound_multi_delitem: collections.abc.Callable[
        [progressbar.multi.MultiBar, str], None
    ] = progressbar.multi.MultiBar.__delitem__
    core_unbound_multi_enter: collections.abc.Callable[
        [progressbar.multi.MultiBar], progressbar.multi.MultiBar
    ] = progressbar.multi.MultiBar.__enter__
    core_unbound_multi_exit: collections.abc.Callable[..., bool | None] = (
        progressbar.multi.MultiBar.__exit__
    )
    core_unbound_multi_getitem: collections.abc.Callable[
        [progressbar.multi.MultiBar, str], progressbar.bar.ProgressBar
    ] = progressbar.multi.MultiBar.__getitem__
    core_unbound_multi_init: collections.abc.Callable[..., None] = (
        progressbar.multi.MultiBar.__init__
    )
    core_unbound_multi_ior: collections.abc.Callable[
        ..., progressbar.multi.MultiBar
    ] = progressbar.multi.MultiBar.__ior__
    core_unbound_multi_setitem: collections.abc.Callable[
        [progressbar.multi.MultiBar, str, progressbar.bar.ProgressBar], None
    ] = progressbar.multi.MultiBar.__setitem__
    core_unbound_multi_clear: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.clear
    core_unbound_multi_flush: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.flush
    core_unbound_multi_get_sorted_bars: collections.abc.Callable[
        [progressbar.multi.MultiBar], list[progressbar.bar.ProgressBar]
    ] = progressbar.multi.MultiBar.get_sorted_bars
    core_unbound_multi_join: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.join
    core_unbound_multi_pop: collections.abc.Callable[
        [progressbar.multi.MultiBar, str], object
    ] = progressbar.multi.MultiBar.pop
    core_unbound_multi_popitem: collections.abc.Callable[
        [progressbar.multi.MultiBar], tuple[str, progressbar.bar.ProgressBar]
    ] = progressbar.multi.MultiBar.popitem
    core_unbound_multi_print: collections.abc.Callable[..., None] = (
        progressbar.multi.MultiBar.print
    )
    core_unbound_multi_render: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.render
    core_unbound_multi_run: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.run
    core_unbound_multi_setdefault: collections.abc.Callable[
        ..., progressbar.bar.ProgressBar | None
    ] = progressbar.multi.MultiBar.setdefault
    core_unbound_multi_start: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.start
    core_unbound_multi_stop: collections.abc.Callable[
        [progressbar.multi.MultiBar], None
    ] = progressbar.multi.MultiBar.stop
    core_unbound_multi_update: collections.abc.Callable[..., None] = (
        progressbar.multi.MultiBar.update
    )
