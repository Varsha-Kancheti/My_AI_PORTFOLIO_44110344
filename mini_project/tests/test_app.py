import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def test_offline_dashboard(self):
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].label, "Recorded usage")
        self.assertEqual(at.metric[4].label, "Current sample bill")
        at.slider[0].set_value(25).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.slider[0].value, 25)

    def test_switch_household_and_month(self):
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        at.sidebar.selectbox[0].set_value("H002").run()
        at.sidebar.selectbox[1].set_value("2026-03").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("2026-03" in x.value for x in at.subheader))

if __name__ == "__main__":
    unittest.main()
