from flashi.core.console import console, info, success, warning


def test_context_labels_are_not_treated_as_rich_markup():
    with console.capture() as capture:
        info("[es] [audio] generating")
        success("[fr] complete")
        warning("[de] warning")

    output = capture.get()
    assert "[es] [audio] generating" in output
    assert "[fr] complete" in output
    assert "[de] warning" in output
