# fjell-streamlit · Python

Displays a permitted Item view in Streamlit and submits changes from a guarded form. The Python host checks access and the expected state on each write.

[Source release 0.1.0](https://github.com/fjellgrunn/python-streamlit/tree/a6a1ef28022ed985bed86a4cab02f9c3bfcc9fe9) · [Tests](tests) · [Integration checks](docs/playbooks.md)

## Submit a partial edit

Show only the permitted fields for the selected key. Recheck the write grant and compare the full saved snapshot at submission. Reject a stale form even when the intervening change affected only a hidden field.

**Public API** · `ItemPanel`, `Access`, `Status`

## Install in an application

Use Python 3.11 or later with Git. Run this in a virtual environment.

```sh
python -m pip install 'fjell-streamlit @ git+https://github.com/fjellgrunn/python-streamlit@a6a1ef28022ed985bed86a4cab02f9c3bfcc9fe9'
```

[API reference](https://getfjell.com/streamlit.html?language=python) · [Diagram](https://getfjell.com/diagrams.html?language=python#flow-streamlit) · [Dependencies](https://getfjell.com/architecture.html?language=python#part-streamlit)

## Run the example

This is a v0.1.0 source project. Start in a clean checkout with Python 3.11+ in a virtual environment.
The sample app uses synthetic data in one local session.

```sh
python -m pip install .
python -m streamlit run examples/demo.py --server.address=127.0.0.1
```

Update the selected field from 7 to 17. The historical record and the record with the same local ID under the other parent stay at 7. Revoking write permission hides the form.

<details>
<summary>Sample application · fixture values and source</summary>

Change Harbor’s first shirt from 7 to 17. The match sheet stays at 7, Summit’s registration zero stays at 7, and switching off coach access removes the form.

```python
# The complete app supplies the reader, policy, session and writer.
from fjell_streamlit import ItemPanel

panel = ItemPanel(model, scope="training", actor=actor)
status = panel.render(
    store, key, "roster", slot="shirt", allow=allowed,
    editable=["shirt"], save=save,
)
```

</details>

## When to use it

Pass a Reader for the authorized database scope and an access policy. Add both an edit list and a conditional save function to enable edits. The widget displays only declared view fields and the writer receives two full Items. A scope change, a different viewer or any revision, including a hidden-field edit, invalidates the old form.

Use Streamlit for a Python-operated dashboard or back office. For a browser client that must receive only projected fields over HTTP, use a server projection and a browser reader. Nullable input, identity moves, bulk writes and application-level approvals need custom forms.

## Connect your application

1. Authenticate the viewer on the server. Resolve the collection, scope, actor and exact key on the server. Use complete identifiers, including zero. Bind your reader and writer to the same authorized collection.
2. Supply `allow(access)`. It must grant the specific actor, scope, key, operation, view and fields with the boolean `True`. A policy error fails closed. Check the requested view before fetching the full Item. A refused write keeps an authorized view readable.
3. Use a stable, distinct ASCII slot for each panel on a page. The session retains a fingerprint of the binding, a fingerprint of the full Item and a random widget nonce. A nonce change discards a previous edit. Avoid storing sensitive records in global Streamlit caches. The host Streamlit process still sees the full Item.
4. Submit only non-nullable scalar fields declared by the view. The widget checks a proposed patch against the domain. Unchanged fields, keys, events and references survive. Your save function enforces business rules, supplies managed events and performs a conditional replacement. Raise `fjell_core.Conflict` if the expected Item is stale. Return normally only for a confirmed write.
5. Use `Status` to show app-specific follow-up. `STALE` requires a fresh decision. `FAILED` may include an uncertain write, so re-read before considering a retry. Reader and writer exception text is kept out of the UI. A domain configuration error raises before data access.

The demo simulates write permission in a single session. In a deployed app, bind permissions to the authenticated user. Test sign-out, concurrent changes and session cleanup. A saved change must leave earlier records intact.

## Verify a change

```sh
python -m pip install -e '.[dev]'
python -m pip check && ruff check src tests && ruff format --check src tests
mypy src && python -m pytest && python examples/check_demo.py && python -m build
```

Use the pinned revisions in this repository. See the [playbooks](docs/playbooks.md)
for failure cases and the [Apache 2.0 license](LICENSE) for terms.
