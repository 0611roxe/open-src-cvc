"""Verify SystemVerilog fatal diagnostics and process status in both engines."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CVC = Path(os.environ.get("CVC", ROOT / "build64/cvc64")).resolve()


class FatalTask(unittest.TestCase):
    def test_exit(self):
        for task, message in [
            ("$fatal;", ""),
            ("$fatal();", ""),
            ('$error("before"); $fatal;', "before"),
            ('$fatal("message");', "message"),
            ("$fatal(0);", ""),
            ("$fatal(1);", ""),
            ('$fatal(2, "stop %0d", 42);', "stop 42"),
            ("$finish;", ""),
        ]:
            for interp in (True, False):
                with self.subTest(task=task, interp=interp):
                    self.check_exit(task, message, interp)

    def check_exit(self, task, message, interp):
        with tempfile.TemporaryDirectory() as work:
            Path(work, "tb.sv").write_text(
                f'module tb; initial begin\n{task}\n$display("UNREACHABLE"); end endmodule\n')
            cmd = [CVC, "-sv", "tb.sv"]
            if interp:
                cmd.insert(1, "+interp")
            else:
                build = subprocess.run(cmd, cwd=work, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, text=True, timeout=30)
                self.assertEqual(build.returncode, 0, build.stdout)
                cmd = ["./cvcsim"]
            run = subprocess.run(cmd, cwd=work, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, timeout=30)
            self.assertNotIn("UNREACHABLE", run.stdout)
            if task == "$finish;":
                self.assertEqual(run.returncode, 0, run.stdout)
                return
            self.assertEqual(run.returncode, 1, run.stdout)
            self.assertIn("$fatal[tb.sv:2]", run.stdout)
            if message:
                self.assertIn(message, run.stdout)


if __name__ == "__main__":
    unittest.main()
