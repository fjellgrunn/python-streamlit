import json
from pathlib import Path

import pytest
from fjell_lib import MemoryStore
from fjell_types import Invalid, Key
from streamlit.testing.v1 import AppTest

from fjell_streamlit import ItemPanel

here = Path(__file__).resolve().parent


def start(mode="edit"):
    app = AppTest.from_file(here / "panel_app.py", default_timeout=20)
    app.session_state["mode"] = mode
    app.run()
    assert not app.exception
    return app


@pytest.mark.parametrize(
    ("mode", "status", "reads"),
    [
        ("deny", "denied", 0),
        ("error", "denied", 0),
        ("truthy", "denied", 0),
        ("wrong", "failed", 1),
        ("failure", "failed", 1),
        ("missing", "empty", 1),
        ("read", "ready", 1),
    ],
)
def test_read_boundary(mode, status, reads):
    app = start(mode)
    assert app.session_state["status"] == status
    assert app.session_state["reads"] == reads
    assert not app.button and not app.number_input
    body = [e.value for group in [app.error, app.warning, app.text, app.info] for e in group]
    assert all("hidden-value" not in s and "sensitive details" not in s for s in body)
    if mode == "read":
        assert "label: Travel" in body


def test_writes_are_explicit_and_patch_only_the_view():
    app = start()
    app.button[0].click().run()
    assert app.session_state["status"] == "unchanged"
    assert app.session_state["writes"] == 0
    app.text_input[0].set_value("Club travel")
    app.checkbox[0].set_value(True)
    app.number_input[0].set_value(0)
    app.button[0].click().run()
    assert not app.exception
    assert app.session_state["status"] == "saved"
    assert app.session_state["writes"] == 1
    data = app.session_state["source"]
    assert data["label"] == "Club travel"
    assert data["secret"] == "hidden-value"
    assert data["enabled"] is True and data["score"] == 0
    assert app.session_state["checks"] == ["read", "write", "read", "write"]


@pytest.mark.parametrize(
    ("mode", "status"), [("conflict", "stale"), ("revoke", "denied"), ("uncertain", "failed")]
)
def test_losing_edit_is_not_retried(mode, status):
    app = start(mode)
    app.text_input[0].set_value("attempt")
    app.button[0].click().run()
    assert app.session_state["status"] == status
    assert app.session_state["writes"] == 0
    assert not app.exception
    assert all("sensitive details" not in e.value for e in app.error)
    app.run()
    assert app.text_input[0].value == "Travel"


def test_change_of_hidden_field_still_invalidates_a_form():
    app = start()
    app.text_input[0].set_value("attempt")
    app.session_state["source"] = app.session_state["source"] | {"secret": "new"}
    app.button[0].click().run()
    assert app.session_state["status"] == "stale"
    assert app.session_state["writes"] == 0
    assert app.text_input[0].value == "Travel"


@pytest.mark.parametrize("context", ["scope", "actor"])
def test_new_scope_or_actor_cannot_inherit_a_submit(context):
    app = start()
    old = app.number_input[0].key
    app.number_input[0].set_value(5)
    app.session_state[context] = "new"
    app.button[0].click().run()
    assert app.session_state["status"] == "ready"
    assert app.session_state["writes"] == 0
    assert app.number_input[0].key != old
    assert app.number_input[0].value == 1


def test_bad_configuration_refuses_before_fetch():
    spec = json.loads((here.parent / "fixtures" / "cup.json").read_text())
    model = spec["items"]["registration"]
    model["views"]["extra"] = ["shirt", "end"]
    key = Key("team", "harbor").child("season", "2026").child("registration", 0)
    with pytest.raises(Invalid):
        ItemPanel(spec, scope="", actor="a")
    panel = ItemPanel(spec, scope="lab", actor="viewer")
    for edit in [("end",), ("position",), ("shirt", "shirt"), "shirt", []]:
        with pytest.raises(Invalid):
            panel.render(
                MemoryStore(),
                key,
                "extra",
                slot="test",
                allow=lambda _: True,
                save=lambda *_: None,
                editable=edit,
            )


def test_club_office_keeps_two_zeros_and_the_match_separate():
    app = AppTest.from_file(here.parent / "examples/demo.py", default_timeout=20).run()
    app.number_input[0].set_value(17)
    app.button[0].click().run()
    assert not app.exception and [m.value for m in app.metric] == ["17", "7"]
    app.selectbox[0].select("Summit FC").run()
    assert app.number_input[0].value == 7
    app.selectbox[0].select("Harbor FC").run()
    assert app.number_input[0].value == 17
    app.toggle[0].set_value(False).run()
    assert not app.number_input
    app.button[0].click().run()
    assert app.metric[0].value == "7"


def test_widget_values_must_pass_domain_validation():
    app = start()
    app.text_input[0].set_value("invalid\0label")
    app.button[0].click().run()
    assert not app.exception
    assert app.session_state["status"] == "invalid"
    assert app.session_state["writes"] == 0
    assert app.session_state["source"]["label"] == "Travel"
