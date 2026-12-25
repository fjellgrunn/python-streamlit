"""A small app for Streamlit's AppTest, with controlled changes between reruns."""

import json
from pathlib import Path

import streamlit as st
from fjell_core import Conflict
from fjell_types import Item

from fjell_streamlit import ItemPanel

fix = Path(__file__).resolve().parents[1] / "fixtures"
model = json.loads((fix / "ledger.json").read_text())
rule = model["items"]["account"]
rule["fields"].update(
    {
        "enabled": {"type": "boolean"},
        "score": {"type": "integer", "min": 0, "max": 10},
        "secret": {"type": "string"},
    }
)
rule["views"]["card"] = ["label", "enabled", "score"]

state = st.session_state
row = json.loads((fix / "ledger-items.json").read_text())[0]
state.setdefault("source", row | {"enabled": False, "score": 1, "secret": "hidden-value"})
state.setdefault("writes", 0)
state.setdefault("reads", 0)
mode = state.get("mode", "edit")
checks = []


class Reader:
    def get(self, key):
        state.reads += 1
        if mode == "missing":
            return None
        if mode == "failure":
            raise OSError("sensitive details")
        if mode == "wrong":
            return Item(state.source | {"key": {"kt": "account", "pk": "other"}})
        return Item(state.source)


def policy(access):
    checks.append(access.operation)
    if mode == "error":
        raise ValueError("sensitive details")
    if mode == "deny":
        return False
    if mode == "truthy":
        return 1
    if mode == "read" and access.operation == "write":
        return False
    return not (mode == "revoke" and len(checks) > 2)


def save(before, after):
    assert before.to_dict() == state.source
    if mode == "conflict":
        raise Conflict
    if mode == "uncertain":
        raise RuntimeError("sensitive details")
    state.source = after.to_dict()
    state.writes += 1


item = Item(state.source)
panel = ItemPanel(model, scope=state.get("scope", "a"), actor=state.get("actor", "viewer"))
state.status = panel.render(
    Reader(),
    item.key,
    "card",
    slot="main",
    allow=policy,
    editable=["label", "score", "enabled"],
    save=save,
).value
state.checks = checks
