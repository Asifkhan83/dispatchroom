from dispatchroom.checks import check_dispatch
from dispatchroom.dispatch import Dispatch


def test_sample_dispatch_has_no_problems() -> None:
    text = open("dispatches/dispatch_01.md", encoding="utf-8").read()
    assert check_dispatch(Dispatch(text)) == []


def test_preview_of_91_characters_has_one_problem() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch and inventory reporting launches this Monday for all our partners

Hi {{first_name}},

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}
"""
    assert len(check_dispatch(Dispatch(text))) == 1


def test_no_first_name_in_the_body_has_one_problem() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi there,

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}
"""
    assert len(check_dispatch(Dispatch(text))) == 1


def test_two_links_has_one_problem_and_http_counts_as_a_link() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)
[Read the guide](http://apextransit.example/guide)

Best regards,
The Apex Transit Solutions Operations Team

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}
"""
    assert len(check_dispatch(Dispatch(text))) == 1


def test_no_footer_and_no_greeting_has_two_problems() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team
"""
    assert len(check_dispatch(Dispatch(text))) == 2


FOOTER = """
Best regards,
The Apex Transit Solutions Operations Team

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}
"""


def test_long_preview_is_reported_on_line_2() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch and inventory reporting launches this Monday for all our partners

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)
""" + FOOTER
    assert check_dispatch(Dispatch(text)) == ["line 2: preview too long"]


def test_extra_link_is_reported_on_its_own_line() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)
[Read the guide](http://apextransit.example/guide)
""" + FOOTER
    assert check_dispatch(Dispatch(text)) == ["line 9: more than one link"]


def test_long_subject_is_reported_on_line_1() -> None:
    text = """Subject: Apex Transit automated dispatch portal opens Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)
""" + FOOTER
    assert check_dispatch(Dispatch(text)) == ["line 1: too long"]


def test_empty_subject_is_reported_on_line_1() -> None:
    text = """Subject:
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)
""" + FOOTER
    assert check_dispatch(Dispatch(text)) == ["line 1: empty"]


def test_missing_greeting_and_footer_have_no_line_number() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team
"""
    assert check_dispatch(Dispatch(text)) == ["no {{first_name}} greeting", "footer missing"]


def test_footer_before_the_sign_off_is_not_at_the_end() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}

Best regards,
The Apex Transit Solutions Operations Team
"""
    assert check_dispatch(Dispatch(text)) == ["line 8: footer not at the end"]


def test_blank_lines_after_the_footer_are_ok() -> None:
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)
""" + FOOTER + "\n\n\n"
    assert check_dispatch(Dispatch(text)) == []


def test_emoji_preview_counts_length_like_len() -> None:
    # A reader sees 90 characters: 👍🏽 looks like one.
    # len() counts 91: 👍 plus the skin-tone modifier 🏽. We count like len().
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: 👍🏽 Automated vendor dispatch and inventory reporting launches this Monday for our partners.

Hi {{first_name}},

[Open Dispatch Portal](https://apextransit.example/portal)
""" + FOOTER
    assert check_dispatch(Dispatch(text)) == ["line 2: preview too long"]
