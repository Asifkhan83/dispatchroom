from dispatchroom.dispatch import read_dispatch


def test_sample_dispatch_has_one_link_to_the_portal() -> None:
    dispatch = read_dispatch("dispatches/dispatch_01.md")
    assert dispatch.links == ["https://apextransit.example/portal"]


def test_personalize_puts_first_name_in_and_leaves_opt_out_url() -> None:
    dispatch = read_dispatch("dispatches/dispatch_01.md")
    personal = dispatch.personalize("Marcus")
    assert "Hi Marcus," in personal.text
    assert "{{first_name}}" not in personal.text
    assert "{{opt_out_url}}" in personal.text
