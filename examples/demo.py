"""Synthetic, session-local club office. Start with streamlit run examples/demo.py."""

import json
from datetime import UTC, datetime
from pathlib import Path

import fjell_schema as schema
import streamlit as st
from fjell_lib import MemoryStore
from fjell_types import Item, Key, loads

from fjell_streamlit import Access, ItemPanel, Status

HERE = Path(__file__).resolve().parent
FIX = HERE.parent / "fixtures"
model = schema.domain(json.loads((FIX / "cup.json").read_text()))
st.set_page_config(page_title="Club office · Fjell", page_icon="⚽", layout="centered")
if "roster" not in st.session_state:
    st.session_state.roster = loads((FIX / "cup-items.json").read_text())
store = MemoryStore(st.session_state.roster)

intro, art = st.columns([1.6, 1], vertical_alignment="center")
with intro:
    st.caption("FJELL   /   CUP 2026")
    st.title("Club office")
    st.write(
        "Change a shirt for this season. The match sheet keeps the number the player wore on the day."
    )
art.image(str(HERE / "pitch.webp"), width="stretch")
left, right = st.columns(2)
club = left.selectbox("Team", ["Harbor FC", "Summit FC"])
team = "harbor" if club == "Harbor FC" else "summit"
season = Key("team", team).child("season", "2026")
members = store.children("registration", season)
names = {}
for member in members:
    player = store.get(member.reference("player"))
    names[member.key] = schema.project(model, player.to_dict(), "directory")["fields"]["name"]
name = right.selectbox("Player", list(names.values()))
key = next(k for k, v in names.items() if v == name)
coach = st.toggle(
    "Coach access", value=True, help="Simulate the club's permission checks for this session."
)
actor = "coach" if coach else "spectator"


def allowed(access: Access) -> bool:
    return (
        access.scope == "training"
        and access.actor == actor
        and access.key == key
        and access.key.parent() == season
        and access.view == "roster"
        and (access.operation == "read" or (coach and access.fields == ("shirt",)))
    )


def save(before: Item, after: Item) -> None:
    if not coach or before.key != key or before.key.parent() != season:
        raise PermissionError
    updated = after.to_dict()
    updated["events"]["updated"]["at"] = (
        datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )
    store.replace(before, Item(schema.item(model, updated)))
    st.session_state.roster = [store.get(r.key) for r in st.session_state.roster]


panel = ItemPanel(model, scope="training", actor=actor)
with st.container(border=True):
    st.subheader(name)
    result = panel.render(
        store, key, "roster", slot="shirt", allow=allowed, editable=["shirt"], save=save
    )
    if result == Status.STALE:
        st.button("Reload record")
registration = store.get(key)
appearance = next(
    (
        a
        for a in store.children("appearance", Key("match", "m42"))
        if a.reference("registration") == key
    ),
    None,
)
now, then = st.columns(2)
now.metric("Season shirt", registration.to_dict()["shirt"])
then.metric("Match 42 shirt", appearance.to_dict()["shirt"] if appearance else "Did not play")
st.caption("Practice data stays in this browser session. Each team has a registration zero.")
if st.button("Reset practice data"):
    del st.session_state.roster
    st.rerun()
