from dispatchroom.checks import check_subject
from dispatchroom.dispatch import Dispatch


def test_short_subject_has_no_problems() -> None:
    text = "Subject: Apex Dispatch Rollout Starts Monday\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_of_exactly_50_characters_has_no_problems() -> None:
    text = "Subject: Apex Transit automated dispatch portal opens soon.\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_of_51_characters_is_too_long() -> None:
    text = "Subject: Apex Transit automated dispatch portal opens Monday\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == ["too long"]


def test_empty_subject_is_empty() -> None:
    text = "Subject:\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == ["empty"]


def test_subject_of_only_spaces_is_empty() -> None:
    text = "Subject:     \nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == ["empty"]


def test_no_subject_line_is_missing() -> None:
    text = "Preview: Launches Monday.\n\nHi {{first_name}},\n"
    assert check_subject(Dispatch(text)) == ["missing"]


def test_subject_with_no_space_after_colon_has_no_problems() -> None:
    text = "Subject:Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_on_second_line_is_missing() -> None:
    text = "Preview: Launches Monday.\nSubject: Apex Dispatch\n"
    assert check_subject(Dispatch(text)) == ["missing"]


def test_lowercase_subject_has_no_problems() -> None:
    text = "subject: Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_spaces_before_subject_has_no_problems() -> None:
    text = "  Subject: Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_of_49_characters_has_no_problems() -> None:
    text = "Subject: Apex Transit automated dispatch portal opens soon\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_in_capitals_has_no_problems() -> None:
    text = "SUBJECT: Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_subject_in_mixed_case_has_no_problems() -> None:
    text = "SuBjEcT: Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_spaces_before_subject_in_capitals_has_no_problems() -> None:
    text = "  SUBJECT: Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_spaces_after_subject_has_no_problems() -> None:
    text = "Subject:   Apex Dispatch\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == []


def test_emoji_subject_counts_length_like_len() -> None:
    # A reader sees 50 characters: 👍🏽 looks like one.
    # len() counts 51: 👍 plus the skin-tone modifier 🏽. We count like len().
    text = "Subject: 👍🏽 Dispatch Portal Update for the Apex Transit team\nPreview: Launches Monday.\n"
    assert check_subject(Dispatch(text)) == ["too long"]
