"""Smoke and regression tests. Run: python -m unittest scripts/test_toolkit.py -v"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent


class ToolkitTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)

    def run_script(self, name, *args, code=0, stdin=None):
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        out = subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)], cwd=self.dir, env=env,
                             input=stdin, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, code, f"{name} {args}\n{out.stdout}\n{out.stderr}")
        return out.stdout + out.stderr

    def write(self, rel, text):
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    # architecture CLI
    def test_adr_lifecycle(self):
        self.run_script("arch_tools.py", "adr-new", "Use PostgreSQL for orders")
        self.run_script("arch_tools.py", "adr-supersede", "1", "Move orders to CockroachDB")
        listing = self.run_script("arch_tools.py", "adr-list")
        self.assertIn("Superseded by 0002", listing)
        new = next((self.dir / "docs/adrs").glob("0002-*.md")).read_text(encoding="utf-8")
        self.assertIn("# ADR 0002: Move orders to CockroachDB", new)
        self.assertIn("Supersedes 0001", new)

    def test_c4_does_not_overwrite(self):
        self.run_script("arch_tools.py", "init-c4", "--level", "container", "--name", "Shop")
        self.run_script("arch_tools.py", "init-c4", "--level", "container", code=1)

    def test_god_class_threshold(self):
        self.write("src/big.py", "class Big:\n" + "    x = 1\n" * 50)
        self.assertIn("Big", self.run_script("arch_tools.py", "check-god-classes", "src", "--threshold", "20", code=1))
        self.run_script("arch_tools.py", "check-god-classes", "src", "--threshold", "100")

    def test_module_boundaries(self):
        self.write("src/billing/internal/tax.ts", "export default 1\n")
        ok = self.write("src/orders/ok.ts", 'import { pay } from "../billing/api"\nimport x from "../shared/money"\n')
        self.write("src/shared/money.ts", "export default 1\n")
        self.run_script("arch_tools.py", "check-module-boundaries", "src")
        bad = ('import tax from "../billing/internal/tax"\n'
               'import {\n  rate\n} from "../billing/internal/tax"\n'
               'const t = require("../billing/internal/tax")\n')
        ok.write_text(bad, encoding="utf-8")
        self.assertIn("3 violation(s)", self.run_script("arch_tools.py", "check-module-boundaries", "src", code=1))
        ok.unlink()
        self.write("src/orders/a.py", "from billing.internal import tax\nfrom billing.api import pay\n")
        self.assertIn("1 violation(s)", self.run_script("arch_tools.py", "check-module-boundaries", "src", code=1))

    def test_code_metrics(self):
        self.write("src/a.py", "# note\ndef f(x):\n    if x and x > 1:\n        return 'if and or'\n\n    return 0\n")
        data = json.loads(self.run_script("code_metrics.py", "src", "--json"))
        row = data["files"][0]
        self.assertEqual((row["ploc"], row["sloc"], row["cloc"], row["bloc"], row["cc"]), (6, 4, 1, 1, 3))
        self.run_script("code_metrics.py", "src", "--max-cc", "2", code=1)

    def test_capacity(self):
        r = json.loads(self.run_script("capacity_calculator.py", "--dau", "86400", "--reads", "10", "--writes", "1",
                                       "--bytes-per-write", "1000", "--years", "1", "--json"))
        self.assertEqual((r["avg_read_qps"], r["peak_read_qps"], r["avg_write_qps"]), (10.0, 30.0, 1.0))
        self.assertEqual(r["storage_bytes"], 86400 * 1000 * 365)

    # delivery scaffolds
    def test_devops_scaffolds(self):
        self.write("package.json", "{}")
        self.run_script("devops_tools.py", "init-docker")
        self.run_script("devops_tools.py", "init-docker", code=1)
        self.run_script("devops_tools.py", "init-k8s", "order-service")
        self.run_script("devops_tools.py", "init-k8s", "../evil", code=1)
        self.run_script("devops_tools.py", "init-pipeline")
        ci = (self.dir / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("ghcr.io/${{ github.repository }}", ci)
        self.assertNotIn("{{{", ci)

    # agent harness
    def test_memory_and_consolidation(self):
        self.run_script("harness_init.py", "--root", "h")
        self.assertIn("Operating rules", (self.dir / "h/soul.md").read_text(encoding="utf-8"))
        self.run_script("memory_store.py", "--root", "h", "remember", "--fact", "Favorite test framework is pytest")
        self.run_script("memory_store.py", "--root", "h", "remember", "--fact", "api_key=abcdef123456", code=1)
        self.run_script("memory_store.py", "--root", "h", "log-episode", "--session", "s", "--content", "I prefer tabs")
        recall = json.loads(self.run_script("memory_store.py", "--root", "h", "recall", "--query", "pytest tabs"))
        self.assertTrue(recall["semantic_facts"] and recall["episodic_matches"])
        self.assertIn("gate_closed", self.run_script("memory_consolidate.py", "--root", "h"))
        self.assertIn('"facts_distilled": 1', self.run_script("memory_consolidate.py", "--root", "h", "--force"))

    def test_skill_manager(self):
        args = ("--root", "h", "create", "--name", "../Video Prep", "--description", 'Format: "scripts"')
        self.run_script("skill_manager.py", *args)
        self.assertTrue((self.dir / "h/skills/general/video-prep/SKILL.md").is_file())
        self.run_script("skill_manager.py", *args, code=1)

    def test_eval_report(self):
        self.assertIn("SHIP", self.run_script("trace_eval.py"))
        good = {"run_id": "a", "succeeded": True, "total_latency_ms": 10, "tool_events": []}
        slow = {"run_id": "b", "succeeded": True, "total_latency_ms": 9000, "tool_events": []}
        self.write("t.jsonl", json.dumps(good) + "\n" + json.dumps(slow) + "\n")
        report = json.loads(self.run_script("eval_report.py", "--logs", "t.jsonl"))
        self.assertEqual((report["health_rate_pct"], report["failing_runs"][0]["run_id"]), (50.0, "b"))

    def test_job_runner_logs_every_run(self):
        self.run_script("job_runner.py", "--name", "j", "--cmd", "echo hi", "--interval", "0", "--max-runs", "2", "--log", "l.jsonl")
        self.assertEqual(len((self.dir / "l.jsonl").read_text(encoding="utf-8").splitlines()), 2)

    def test_factory_blueprint(self):
        weak = json.loads(self.run_script("factory_blueprint.py", "check", "--name", "X", "--recurring", "yes", "--json"))
        self.assertEqual((weak["score"], weak["tier"]), (1, "weak"))
        body = self.run_script("factory_blueprint.py", "blueprint", "--name", "Decks")
        self.assertIn("## Eval Suite", body)

    # manager helpers
    def test_lint_brief(self):
        full = "Summarize last month's calls on one page, because we pick a training topic. Use only transcripts. Done when every claim has a quote."
        self.assertIn("4/4", self.run_script("manager_tools.py", "lint-brief", stdin=full))
        tr = "Geçen ayki görüşmelerden tek sayfalık özet çıkar. Amaç: eğitim konusu seçmek. Sadece dökümleri kullan. Bitti tanımı: her tespitte alıntı."
        self.assertIn("4/4", self.run_script("manager_tools.py", "lint-brief", stdin=tr))
        self.assertIn("MISSING", self.run_script("manager_tools.py", "lint-brief", stdin="fix it", code=1))

    def test_template_brief_passes_lint(self):
        self.run_script("manager_tools.py", "lint-brief", ROOT / "tools/brief-template.md")

    def test_meetings_backlog_handoff(self):
        shutil.copy(ROOT / "tools/meeting-note-template.md", self.dir / "2026-01-02.md")
        out = self.run_script("manager_tools.py", "scan-meetings", ".", "--date", "2026-01-02")
        self.assertIn("2 open task(s)", out)
        self.assertNotIn("none marked", out)
        self.run_script("manager_tools.py", "backlog", "--add", "Report support themes")
        self.assertIn("support themes", self.run_script("manager_tools.py", "backlog"))
        self.run_script("manager_tools.py", "backlog", "--scaffold", "support-themes")
        self.run_script("manager_tools.py", "handoff", "Simplify payments")
        self.run_script("manager_tools.py", "handoff", "Simplify payments", code=1)

    def test_audit_and_snapshot(self):
        self.write("AGENTS.md", "- NEVER touch the billing folder\n" * 160)
        self.write(".claude/settings.json", "{}")
        self.write(".claude/settings.local.json", "{}")
        out = self.run_script("manager_tools.py", "audit-rules", code=1)
        self.assertIn("Shouted rules: 160", out)
        self.assertIn("2 file(s) copied", self.run_script("manager_tools.py", "snapshot"))

    def test_api_runner_dry_run(self):
        self.write("s.md", "You are terse.")
        body = json.loads(self.run_script("skill_api_runner.py", "--skill", "s.md", "--prompt", "hi", "--effort", "low", "--dry-run"))
        self.assertEqual(body["output_config"], {"effort": "low"})
        self.assertNotIn("thinking", body)

    def test_layout(self):
        self.run_script("validate_toolkit.py", *(["--allow-temp"] if (ROOT / "temp").exists() else []))


if __name__ == "__main__":
    unittest.main()
