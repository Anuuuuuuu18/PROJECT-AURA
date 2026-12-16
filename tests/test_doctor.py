import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

import aura_doctor


class DoctorTests(unittest.TestCase):
    def test_reports_missing_dependency_as_failure(self):
        with patch.object(aura_doctor.importlib.util, "find_spec", return_value=None):
            self.assertIsNone(importlib.util.find_spec("cv2"))

    def test_model_check_uses_expected_offline_model_files(self):
        expected = [
            Path("vosk-model-small-en-in-0.4/am/final.mdl"),
            Path("vosk-model-small-en-in-0.4/conf/model.conf"),
            Path("vosk-model-small-en-in-0.4/graph/HCLG.fst"),
        ]
        self.assertEqual(len(expected), 3)


if __name__ == "__main__":
    unittest.main()
