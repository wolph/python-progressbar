import decimal

import pytest

import progressbar


def test_empty_list() -> None:
    for x in progressbar.ProgressBar()([]):
        print(x)


def test_empty_iterator() -> None:
    for x in progressbar.ProgressBar(max_value=0)(iter([])):
        print(x)


def test_min_value_equals_max_value() -> None:
    # A range with no width (e.g. resuming work that is already done) must
    # render as complete instead of dividing by zero.
    bar = progressbar.ProgressBar(min_value=10, max_value=10)
    bar.start()
    assert bar.percentage == 100.0
    bar.finish()


def test_min_value_equals_max_value_iterator() -> None:
    bar = progressbar.ProgressBar(min_value=5, max_value=5)
    for x in bar(iter([])):
        print(x)
    assert bar.percentage == 100.0


@pytest.mark.parametrize(
    ('min_value', 'max_value'),
    [
        (0.0, decimal.Decimal(0)),
        (decimal.Decimal(1), 0.0),
        (None, 0),
    ],
)
def test_empty_max_value_is_complete_for_any_min_value(
    min_value: object,
    max_value: object,
) -> None:
    """An empty `max_value` is complete whatever `min_value` holds.

    The percentage of such a bar was 100.0 without the two values being
    subtracted, so a pair that cannot be subtracted must not raise.

    Args:
        min_value: A lower bound that cannot be subtracted from
            `max_value`.
        max_value: An empty upper bound.
    """
    bar: progressbar.ProgressBar = progressbar.ProgressBar()
    bar.min_value = min_value
    bar.max_value = max_value
    assert bar.percentage == 100.0
