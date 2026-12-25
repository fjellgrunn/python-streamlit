# Using fjell-streamlit 0.1.0 with an agent

A Python UI reruns after interaction. A displayed view, an unsaved edit and a committed operation need separate state.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `ItemPanel`, `Access`, `Status`. Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

Bind the panel to an authorized projection and explicit save callback. Use the Streamlit application tests to distinguish rerender, changed scope, rejected patch and successful submit.

**Skip it when appropriate.** A read-only table of aggregate facts can be rendered directly when it has no Item identity or editable fields.

**First test.** Switch owners or revoke access while an edit is pending. Clear the old form and suppress its submission. Simulate a stale save and show recovery.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.

---

## Working in the source repository

The following project notes apply to the source checkout. Some commands and links refer to tests or tools omitted from installed packages. Check the cited revision before comparing results.

# Working on python-streamlit

Can a coach change a season shirt while the historical match stays accurate? ItemPanel renders an authorized view of one Fjell Item inside a Streamlit session. It lets a coach submit selected fields against the version they saw. A spectator can read the same view with editing turned off.

## Decide before coding

Pass a Reader for the authorized database scope and an access policy. Add both an edit list and a conditional save function to enable edits. The widget displays only declared view fields and the writer receives two full Items. A scope change, a different viewer or any revision, including a hidden-field edit, invalidates the old form.

Use Streamlit for a Python-operated dashboard or back office. For a browser client that must receive only projected fields over HTTP, use a server projection and a browser reader. Nullable input, identity moves, bulk writes and application-level approvals need custom forms.

1. Identify the authorized scope, kind, ID type, complete nearest-parent-first path and required operations. A role or label from a URL is insufficient to authorize a read.
2. Read [the runnable example](examples/demo.py) and [playbooks](docs/playbooks.md). Reproduce the smallest relevant case with synthetic data.
3. Add the missing test first. Keep versioned fixtures and existing consumers working. A change to stored bytes needs a new format, a compatibility reader and a reviewed migration.
4. Test the public interface and an error path. Do not turn a missing feature into a quiet fallback. Leave real user records, production environments and release tags alone.
5. Report the revision, runtime, commands, failures, evidence and limits. Keep credentials, full records and physical keys out of logs.

## Verify here

Use Python 3.11+ in a virtual environment. The practice board is entirely session-local. The two teams, match and players come from synthetic fixtures. There are no service credentials.

```sh
python -m pip install -e '.[dev]'
python -m pip check && ruff check src tests && ruff format --check src tests
mypy src && python -m pytest && python examples/check_demo.py && python -m build
```

Change Harbor’s first shirt from 7 to 17. The match sheet stays at 7, Summit’s registration zero stays at 7, and switching off coach access removes the form.

The tests exercise a real Streamlit rerun with synthetic stores. The example demonstrates policy integration. It includes no identity provider or deployment configuration.
