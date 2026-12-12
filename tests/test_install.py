from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import install_skill as inst

class InstallTests(unittest.TestCase):
    def test_codex_and_claude_receipts(self):
        with TemporaryDirectory() as folder:
            project=Path(folder)
            for host, name in [("codex",".agents"),("claude",".claude")]:
                p=inst.install(project,host)
                self.assertEqual(p,project/name/"skills"/inst.SLUG)
                self.assertTrue((p/"SKILL.md").read_text().startswith("---\n"))
                self.assertTrue((p/"examples/last-train/scene.py").is_file())
                with self.assertRaises(FileExistsError):
                    inst.install(project,host)

    def test_no_symlink_redirection(self):
        with TemporaryDirectory() as folder:
            project=Path(folder)
            (project/".agents").symlink_to(project)
            with self.assertRaises(ValueError):
                inst.install(project,"codex")

if __name__=="__main__":
    unittest.main()
