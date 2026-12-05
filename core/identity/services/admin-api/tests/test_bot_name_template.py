"""The deployment's default bot name, made from the person the bot joins for."""
from admin_api.app.bot_name import default_bot_name


def test_unset_is_the_fixed_name(monkeypatch):
    monkeypatch.delenv("VEXA_BOT_NAME_TEMPLATE", raising=False)
    assert default_bot_name("Jana Nováková", "jana@example.com") == "Vexa"


def test_the_template_names_the_person(monkeypatch):
    monkeypatch.setenv("VEXA_BOT_NAME_TEMPLATE", "{name} - zapisovatel")
    assert default_bot_name("Jana Nováková", "jana@example.com") == "Jana Nováková - zapisovatel"


def test_a_person_without_a_name_is_named_by_their_address():
    assert default_bot_name("", "jana.novakova@example.com", "{name} - notes") == "Jana Novakova - notes"
    assert default_bot_name(None, None, "{name} - notes") == "notes"


def test_a_template_without_the_placeholder_is_one_name_for_everybody():
    assert default_bot_name("Jana", "jana@example.com", "Notetaker") == "Notetaker"


def test_the_name_fits_the_teams_guest_rule():
    # Teams admits letters, digits, spaces and - ' . _ @ ; anything else disables its Join button.
    made = default_bot_name("Nováková, Jana (Sales)", "j@example.com", "{name}: notes")
    assert made == "Nováková Jana Sales notes"
    assert default_bot_name("O'Brien-Smith", None, "{name}") == "O'Brien-Smith"


def test_the_name_is_never_empty_and_never_too_long():
    assert default_bot_name("()", None, "{name}") == "Vexa"
    assert len(default_bot_name("x" * 300, None, "{name} - notes")) <= 100
