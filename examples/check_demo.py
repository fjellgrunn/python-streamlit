"""Exercise the actual app in Streamlit's headless test runner."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

app = AppTest.from_file(Path(__file__).with_name("demo.py"), default_timeout=20).run()
assert not app.exception
assert app.number_input[0].value == 7
app.number_input[0].set_value(17)
app.button[0].click().run()
assert not app.exception and app.success
assert [m.value for m in app.metric] == ["17", "7"]
app.selectbox[0].select("Summit FC").run()
assert app.number_input[0].value == 7
app.toggle[0].set_value(False).run()
assert len(app.number_input) == 0
print("Harbor 17 · match 7 · Summit 7 · spectator read-only")
