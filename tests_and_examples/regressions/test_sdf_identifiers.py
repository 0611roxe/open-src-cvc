"""Check both SDF name lookup and propagation through a two-cell path."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CVC = Path(os.environ.get("CVC", ROOT / "build64/cvc64")).resolve()

DESIGN = r"""`timescale 1ps/1ps
module Buffer(input A, output Y);
  buf (Y, A);
  specify (A => Y) = 0; endspecify
endmodule
module Chip(input A, output Y);
  wire mid;
  Buffer DRIVER (A, mid), sink$1 (mid, Y);
endmodule
module tb;
  reg a;
  wire y;
  Chip dut(a, y);
  initial begin a = 0; #100 a = 1; #100 a = 0; #100 $finish; end
  always @(y) if ($time >= 100) $display("EDGE %0t %b", $time, y);
endmodule
"""

SDF = r"""(DELAYFILE
 (SDFVERSION "3.0") (DESIGN "Chip") (DIVIDER /) (TIMESCALE 1ps)
 (CELL (CELLTYPE "Chip") (INSTANCE)
   (DELAY (ABSOLUTE (INTERCONNECT DRIVER/Y sink$1/A (7) (9)))))
 (CELL (CELLTYPE "Buffer") (INSTANCE DRIVER)
   (DELAY (ABSOLUTE (IOPATH A Y (20) (30)))))
 (CELL (CELLTYPE "Buffer") (INSTANCE sink$1)
   (DELAY (ABSOLUTE (IOPATH A Y (3) (5)))))
)
"""


class SdfIdentifiers(unittest.TestCase):
    def test_names(self):
        for verilog, sdf in [
            ("u$0", r"u\$0"),
            ("u$0$1", r"u\$0\$1"),
            ("u$0", "u$0"),
            (r"\$first", r"\$first"),
            (r"\u$0.part", r"u\$0\.part"),
            (r"\u$0[2]", r"u\$0\[2\]"),
        ]:
            for interp in (True, False):
                with self.subTest(sdf=sdf, interp=interp):
                    self.check_path(verilog, sdf, interp)

    def check_path(self, verilog, sdf, interp):
        with tempfile.TemporaryDirectory() as work:
            Path(work, "tb.v").write_text(DESIGN.replace("DRIVER", verilog))
            Path(work, "test.sdf").write_text(SDF.replace("DRIVER", sdf))
            cmd = [CVC, "+maxdelays", "+sdf_annotate", "test.sdf+tb.dut", "tb.v"]
            if interp:
                cmd.insert(1, "+interp")
            for args in ([cmd] if interp else [cmd, ["./cvcsim"]]):
                result = subprocess.run(args, cwd=work, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertNotRegex(result.stdout, r"ERROR\*\*|[1-9]\d* SDF Errors")
            # Rise at 100 + 20 + 7 + 3, fall at 200 + 30 + 9 + 5 ps.
            self.assertEqual(re.findall(r"^EDGE (\d+) (.)$", result.stdout, re.M),
                             [("130", "1"), ("244", "0")], result.stdout)


if __name__ == "__main__":
    unittest.main()
