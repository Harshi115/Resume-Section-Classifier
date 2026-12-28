import unittest
from pathlib import Path
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest=None

@unittest.skipIf(AppTest is None,"Streamlit not installed locally")
class InterfaceTests(unittest.TestCase):
    def test_sample_workflow(self):
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
        self.assertEqual(len(app.exception),0)
        app.radio[0].set_value("Sample resume").run()
        button=next(b for b in app.button if b.label=="Classify sections")
        button.click().run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any(m.label=="Sections" for m in app.metric))
