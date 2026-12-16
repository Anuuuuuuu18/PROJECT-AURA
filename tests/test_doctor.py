import tempfile
import unittest
from pathlib import Path

from aura_doctor import model_files_present


class DoctorTests(unittest.TestCase):
    def test_model_check_passes_when_required_files_exist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (
                "vosk-model-small-en-in-0.4/am/final.mdl",
                "vosk-model-small-en-in-0.4/conf/model.conf",
                "vosk-model-small-en-in-0.4/graph/HCLG.fst",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("test", encoding="utf-8")
            self.assertTrue(model_files_present(root))

    def test_model_check_fails_when_a_required_file_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(model_files_present(Path(directory)))


if __name__ == "__main__":
    unittest.main()
