from dispatchroom import check_dispatch


def test_sample_dispatch_has_no_problems():
    text = open("dispatches/dispatch_01.md", encoding="utf-8").read()
    assert check_dispatch(text) == []


def test_preview_of_91_characters_has_one_problem():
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
    assert len(check_dispatch(text)) == 1


def test_no_first_name_in_the_body_has_one_problem():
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
    assert len(check_dispatch(text)) == 1


def test_two_links_has_one_problem_and_http_counts_as_a_link():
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
    assert len(check_dispatch(text)) == 1


def test_no_footer_and_no_greeting_has_two_problems():
    text = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

The portal goes live on Monday.

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team
"""
    assert len(check_dispatch(text)) == 2
