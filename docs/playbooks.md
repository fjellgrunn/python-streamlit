# Streamlit playbooks · Python

## Choose the boundary

Can a coach change a season shirt while the historical match stays accurate? ItemPanel renders an authorized view of one Fjell Item inside a Streamlit session. It lets a coach submit selected fields against the version they saw. A spectator can read the same view with editing turned off.

Use Streamlit for a Python-operated dashboard or back office. For a browser client that must receive only projected fields over HTTP, use a server projection and a browser reader. Nullable input, identity moves, bulk writes and application-level approvals need custom forms.

## Reproduce a lost edit

1. Start [the demo](../examples/demo.py). Select Harbor FC, Mina Solberg and the registration under the 2026 season. Observe the separate historical shirt.
2. Change shirt to 17 and save. Revisit the selection after switching clubs. Confirm the update belongs to Harbor even though both first registrations have numeric ID zero.
3. Use [the AppTest suite](../tests/test_panel.py) to change only the hidden field between display and submit. Require a stale result and zero writes. Change the actor and require the old widget key to disappear.
4. Replace the memory store with a server-owned, fully authorized reader and compare-and-replace callback. Do not reuse the training toggle for real access.

## Probe the limits

- Refuse access before fetching. Check the count of reads and the absence of form widgets.
- Make the policy raise, revoke write access before submission and return a different key. Check that neither an exception message nor the wrong record is shown.
- Save boolean false and integer zero as actual values. Include a null character in a text edit and confirm that validation prevents a write.
- Simulate an unknown save outcome. Verify there is no automatic second call.

## Evidence for review

```sh
python -m pip install -e '.[dev]'
python -m pip check && ruff check src tests && ruff format --check src tests
mypy src && python -m pytest && python examples/check_demo.py && python -m build
```

Change Harbor’s first shirt from 7 to 17. The match sheet stays at 7, Summit’s registration zero stays at 7, and switching off coach access removes the form.

The tests exercise a real Streamlit rerun with synthetic stores. The example demonstrates policy integration. It includes no identity provider or deployment configuration.

Return the commit, observed pass/fail counts, one positive and one negative case, plus any unverified behavior. Never paste the connection string, document, physical address or customer identifiers.
