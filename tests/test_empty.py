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
