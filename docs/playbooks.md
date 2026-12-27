# Streamlit playbooks · Python

## Choose the boundary

Displays a permitted Item view in Streamlit and submits changes from a guarded form. The Python host checks access and the expected state on each write.

Use Streamlit for a Python-operated dashboard or back office. For a browser client that must receive only projected fields over HTTP, use a server projection and a browser reader. Nullable input, identity moves, bulk writes and application-level approvals need custom forms.

## Reject a stale form

1. Open [the demo](../examples/demo.py). Select a record with local ID `0` and inspect the fields permitted for the current actor.
2. Change the editable value from 7 to 17. Fetch the same local ID under another parent and verify its value is unchanged. Reopen the original record and confirm 17.
3. Use [the AppTest suite](../tests/test_panel.py) to change only a hidden field between display and submission. Require a stale result and zero writes. Change the actor and require the old widget key to disappear.
4. Supply a server-owned, authorized reader and compare-and-replace callback. Bind the actor to the authenticated session. The demo permission control only simulates access changes.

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

Update the selected field from 7 to 17. The historical record and the record with the same local ID under the other parent stay at 7. Revoking write permission hides the form.

The tests exercise a real Streamlit rerun with synthetic stores. The example demonstrates policy integration. It includes no identity provider or deployment configuration.

Return the commit, observed pass/fail counts, one positive and one negative case, plus any unverified behavior. Never paste the connection string, document, physical address or customer identifiers.
