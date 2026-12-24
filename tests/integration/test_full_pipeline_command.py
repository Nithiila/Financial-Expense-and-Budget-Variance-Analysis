import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts.run_full_pipeline import ROOT, main, workflow_commands


class FullPipelineCommandTests(TestCase):
    def test_stage_order_and_paths(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            commands = workflow_commands(root / "raw", root / "finance.db", "2026-06-01", root / "june.xlsx", root / "figures")
            self.assertEqual([command[2] for command in commands], [
                "scripts.generate_synthetic_data", "scripts.validate_datasets",
                "scripts.load_database", "scripts.generate_monthly_report",
                "scripts.generate_report_figures",
            ])
            self.assertTrue(all(command[0] == sys.executable for command in commands))
            self.assertIn(str(root / "raw"), commands[0])
            self.assertIn(str(root / "raw"), commands[2])
            self.assertIn(str(root / "finance.db"), commands[2])
            self.assertIn(str(root / "finance.db"), commands[3])
            self.assertIn(str(root / "finance.db"), commands[4])

    def test_stops_after_failed_validation(self):
        with patch("scripts.run_full_pipeline.subprocess.run") as run:
            run.side_effect = [None, subprocess.CalledProcessError(1, "validation")]
            result = main(["--report-month", "2026-06-01"])
        self.assertEqual(result, 1)
        self.assertEqual(run.call_count, 2)
        self.assertTrue(all(call.kwargs == {"cwd": ROOT, "check": True} for call in run.call_args_list))
