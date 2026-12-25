"""Render an authorized Fjell projection and submit explicit, guarded edits in Streamlit."""

from __future__ import annotations

import hashlib
import json
import re
import secrets
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Literal

import fjell_schema as schema
import streamlit as st
from fjell_core import Conflict, Reader
from fjell_types import Item, Key, check
from fjell_validation import validate_result

__all__ = ["Access", "ItemPanel", "Status"]


class Status(StrEnum):
    READY = "ready"
    DENIED = "denied"
    EMPTY = "empty"
    FAILED = "failed"
    STALE = "stale"
    UNCHANGED = "unchanged"
    INVALID = "invalid"
    SAVED = "saved"


@dataclass(frozen=True, slots=True)
class Access:
    """An application policy must grant a specific view and optional edit fields."""

    scope: str
    actor: str
    key: Key
    view: str
    operation: Literal["read", "write"]
    fields: tuple[str, ...]


Policy = Callable[[Access], bool]
Writer = Callable[[Item, Item], None]


def _stamp(values: list[Any]) -> str:
    return hashlib.sha256(
        json.dumps(values, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def _may(policy: Policy, access: Access) -> bool:
    try:
        return policy(access) is True
    except Exception:
        return False


def _widget(name: str, value: Any, spec: dict[str, Any], widget: str) -> Any:
    title = name.replace("_", " ").capitalize()
    if spec["type"] == "integer":
        return st.number_input(
            title,
            min_value=int(spec.get("min", -(2**53 - 1))),
            max_value=int(spec.get("max", 2**53 - 1)),
            value=int(value),
            step=1,
            key=widget,
        )
    if spec["type"] == "boolean":
        return st.checkbox(title, value=bool(value), key=widget)
    return st.text_input(title, value=str(value), key=widget)


class ItemPanel:
    """One trusted viewer and scope. Recreate during each Streamlit rerun."""

    def __init__(self, profile: dict[str, Any], *, scope: str, actor: str) -> None:
        self._domain = schema.domain(profile)
        check(
            all(isinstance(x, str) and 0 < len(x) <= 256 for x in (scope, actor)),
            "invalid context",
        )
        self._scope = scope
        self._actor = actor

    def render(
        self,
        reader: Reader,
        key: Key,
        view: str,
        *,
        slot: str,
        allow: Policy,
        editable: Sequence[str] = (),
        save: Writer | None = None,
    ) -> Status:
        """Render one server-fetched view. Supply a conditional writer to enable edits.

        slot is a stable UI location, unique within the page. All fields must be
        declared by the requested view. Nullable fields are display-only.
        """
        check(
            isinstance(slot, str) and re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,63}", slot),
            "invalid panel slot",
        )
        state = "fjell_slot_" + slot
        schema.key(self._domain, key.to_dict())
        spec = self._domain["items"][key.kt]
        check(isinstance(view, str) and view in spec["views"], "unknown view")
        visible = tuple(spec["views"][view])
        check(
            not isinstance(editable, (str, bytes))
            and all(isinstance(x, str) for x in editable),
            "invalid edit list",
        )
        fields = tuple(editable)
        check(bool(fields) == (save is not None), "supply an edit list and writer together")
        check(
            len(set(fields)) == len(fields) and set(fields) <= set(visible),
            "edits outside view",
        )
        check(
            all(not spec["fields"][f].get("nullable", False) for f in fields),
            "nullable edits require a custom form",
        )
        read = Access(self._scope, self._actor, key, view, "read", visible)
        write = Access(self._scope, self._actor, key, view, "write", fields)
        if not _may(allow, read):
            st.session_state.pop(state, None)
            st.info("This view is unavailable.")
            return Status.DENIED
        try:
            current = reader.get(key)
            validate_result(key, current)
            if current is None:
                st.session_state.pop(state, None)
                st.info("No record found.")
                return Status.EMPTY
            raw = current.to_dict()
            projected = schema.project(self._domain, raw, view)["fields"]
        except Exception:
            st.session_state.pop(state, None)
            st.error("The record could not be read. Try again later.")
            return Status.FAILED
        if save is None or not _may(allow, write):
            st.session_state.pop(state, None)
            for name in visible:
                st.text(f"{name}: {projected[name]}")
            return Status.READY

        # Fingerprints stay server-side. A random nonce gives a new widget group
        # to a new identity, actor or revision, even on a shared page rerun.
        identity = _stamp(
            [
                self._domain["name"],
                self._domain["version"],
                self._scope,
                self._actor,
                key.token(),
                view,
                visible,
                fields,
            ]
        )
        revision = _stamp([raw])
        prior = st.session_state.get(state)
        changed = prior is not None and prior[0] == identity and prior[1] != revision
        nonce = (
            prior[2]
            if prior is not None and prior[:2] == (identity, revision)
            else secrets.token_hex(12)
        )
        st.session_state[state] = (identity, revision, nonce)
        if changed:
            st.warning("The record changed. Review the current values before saving.")
        with st.form("fjell_" + nonce):
            values = {}
            for name in visible:
                if name in fields:
                    values[name] = _widget(
                        name, projected[name], spec["fields"][name], nonce + "_" + name
                    )
                else:
                    st.text(f"{name}: {projected[name]}")
            submitted = st.form_submit_button(
                "Save changes", type="primary", key=nonce + "_submit"
            )
        if changed:
            return Status.STALE
        if not submitted:
            return Status.READY
        if not _may(allow, read) or not _may(allow, write):
            st.session_state.pop(state, None)
            st.warning("Your permissions changed. Reopen this view.")
            return Status.DENIED
        changes = {
            k: v
            for k, v in values.items()
            if type(v) is not type(projected[k]) or v != projected[k]
        }
        if not changes:
            st.info("No changes to save.")
            return Status.UNCHANGED
        try:
            next_item = Item(schema.patch(self._domain, raw, changes, fields))
        except ValueError:
            st.warning("Check the fields and try again.")
            return Status.INVALID
        try:
            save(current, next_item)
        except Conflict:
            st.session_state.pop(state, None)
            st.warning("A newer edit won. Reload before editing again.")
            return Status.STALE
        except Exception:
            st.session_state.pop(state, None)
            st.error("Save could not be confirmed. Reload and check the record.")
            return Status.FAILED
        st.session_state.pop(state, None)
        st.success("Changes saved.")
        return Status.SAVED
