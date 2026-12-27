"""Exercise the user-facing commands in isolated external workspaces."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/mcmops.py"
HOOK = ROOT / "plugins/mcmops/hooks/guard_frozen.py"


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "模拟 contest"
        self.init = ("init", "--name", "demo", "--tasks", "2", "--out", self.root)
        self.cli(*self.init)
        self.lock = self.root / "LOCK.md"
        self.metrics = self.root / "results/q1/metrics.json"

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, "-X", "utf8", CLI, *args],
                                capture_output=True, encoding="utf8")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def state(self, q, state, code=0):
        return self.cli("lock", q, "--state", state, "--dir", self.root, code=code)

    def guard(self, target, content="", external=False):
        payload = {"cwd": str(ROOT if external else self.root),
                   "toolCall": {"args": {"path": str(target), "content": content}}}
        out = subprocess.check_output([sys.executable, HOOK], input=json.dumps(payload), text=True)
        return json.loads(out)["decision"]

    def test_invalid_results_leave_lock_unchanged(self):
        self.state("q1", "ACTIVE")
        before = self.lock.read_bytes()
        for raw in (None, "{", "null", "{}", '{"is_mock":false}', '{"task":"q1","v":NaN}',
                    '{"task":"q1","v":[1,Infinity]}', '{"task":"q1","is_mock":true,"v":1}', '{"task":"q1","v":true}', '{"task":"q2","v":1}', '{"v":1}'):
            with self.subTest(raw=raw):
                if raw is not None:
                    self.metrics.write_text(raw, encoding="utf8")
                self.assertIn("FREEZE_REJECTED", self.state("q1", "FROZEN", 1))
                self.assertEqual(before, self.lock.read_bytes())
        self.cli(*self.init, code=1)
        self.assertEqual(before, self.lock.read_bytes())

    def finish_main(self):
        (self.root / "paper/main.tex").write_text(
            r"\documentclass{article}\begin{document}Results."
            r"\input{sections/q1}\input{sections/q2}\end{document}", encoding="utf8")

    def test_two_tasks(self):
        check = ("check", "--dir", self.root, "--strict")
        self.cli(*check)
        self.cli(*check, "--final", code=1)
        self.state("q1", "ACTIVE")
        self.metrics.write_text('{"task":"q1","is_mock":false,"score":0}', encoding="utf8")
        self.state("q1", "FROZEN")
        self.cli(*check, "--final", code=1)
        self.assertEqual(self.guard("src/q1/test.py"), "deny")
        self.assertEqual(self.guard(self.root / "src/q1/test.py", external=True), "deny")
        self.assertEqual(self.guard("src/q2/test.py"), "allow")
        pull = ("pull", "three_r_stability_and_envelope", "--to", self.root, "--task", "q1")
        self.cli(*pull, "--force", code=1)
        self.state("q2", "ACTIVE")
        (self.root / "results/q2/metrics.json").write_text('{"task":"q2","scores":[2.1]}', encoding="utf8")
        self.state("q2", "FROZEN")
        self.assertIn("empty", self.cli(*check, "--final", code=1))
        for q in ("q1", "q2"):
            (self.root / f"paper/sections/{q}.tex").write_text("Test result.", encoding="utf8")
        self.cli(*check, "--final", code=1)
        for q in ("q1", "q2"):
            self.cli("review", q, "--dir", self.root)
        self.assertIn("template placeholders", self.cli("check", "--final", "--dir", self.root, code=1))
        self.finish_main()
        self.cli(*check, "--final")
        self.assertIn("check --final --strict", self.cli("status", "--dir", self.root))
        self.metrics.unlink()
        self.cli(*check, "--final", code=1)
        self.state("q1", "ACTIVE")
        self.cli(*pull)

    def test_mock_handoff_and_recovery(self):
        subprocess.run([sys.executable, self.root / "src/mock_handoff_example.py"], check=True)
        status = json.loads(self.cli("status", "--dir", self.root, "--format", "json"))
        self.assertIn("Mock", status["tasks"]["q1"]["next_action"])
        self.assertEqual(status["tasks"]["q1"]["handoff_count"], 1)
        self.assertIn("is_mock=true", self.state("q1", "FROZEN", 1))
        (self.root / "results/q1/handoff_q1_to_q2.csv").write_text("id,score\nA,0.75\n", encoding="utf8")
        self.metrics.write_text('{"task":"q1","mean_score":0.75}', encoding="utf8")
        self.state("q1", "FROZEN")

    def test_resume_from_outline(self):
        path = self.root / "OUTLINE.md"
        original = self.cli("outline", "--dir", self.root)
        self.assertIn("# demo", original)
        self.assertEqual(original.count("### Q"), 2)
        self.assertIn("results/q2/", original)
        self.assertNotIn("{{", original)
        step = "Q2 核对设备清单与日产能上限"
        updated = "\n".join("- 下一步：" + step if line.startswith("- 下一步：") else line
                            for line in original.splitlines())
        path.write_text(updated, encoding="utf8")
        self.assertIn(step, self.cli("status", "--dir", self.root))
        data = json.loads(self.cli("status", "--dir", self.root, "--format", "json"))
        self.assertEqual(data["outline"]["下一步"], step)
        hook = ROOT / "plugins/mcmops/hooks/session_start.py"
        brief = subprocess.check_output([sys.executable, hook], text=True,
                                        input=json.dumps({"cwd": str(self.root / "src/q2")}))
        self.assertIn("OUTLINE.md", brief)
        self.assertIn("WORKFLOW.md", brief)

    def test_add_guides_to_existing_contest(self):
        path = self.root / "OUTLINE.md"
        guide = self.root / "WORKFLOW.md"
        path.unlink()
        guide.unlink()
        self.state("q2", "ACTIVE")
        before = self.lock.read_bytes()
        self.cli("outline", "--dir", self.root, code=1)
        self.assertFalse(path.exists())
        self.cli("outline", "--init", "--dir", self.root)
        self.assertTrue(guide.is_file())
        self.assertIn("### Q2", path.read_text(encoding="utf8"))
        path.write_text("保留团队批注", encoding="utf8")
        guide.unlink()
        self.cli("outline", "--init", "--dir", self.root)
        self.assertTrue(guide.is_file())
        self.assertEqual(path.read_text(encoding="utf8"), "保留团队批注")
        self.assertEqual(self.lock.read_bytes(), before)

    def test_section_writing_and_figures(self):
        paper = self.root / "paper"
        self.assertTrue((paper / "WRITING.md").is_file())
        section = paper / "sections/q1.tex"
        self.metrics.write_text('{"task":"q1","value":10}', encoding="utf8")
        self.assertIn("WRITING.md", self.state("q1", "FROZEN"))
        self.assertIn("撰写", self.cli("status", "--dir", self.root))
        check = ("check", "--dir", self.root)
        section.write_text(r"\subsection{Demand}\label{sec:q1} % pending", encoding="utf8")
        self.assertIn("empty", self.cli(*check, "--final", code=1))
        section.write_text(r"Demand.\includegraphics{../results/q1/result}", encoding="utf8")
        self.assertIn("paper/sections/q1.tex", self.cli(*check, code=1))
        section.write_text(r"Demand. % \includegraphics{missing}", encoding="utf8")
        self.cli(*check)
        self.assertIn("已有正文", self.cli("status", "--dir", self.root))
        section.unlink()
        self.assertIn("Missing section", self.cli(*check, code=1))
        outline = self.root / "OUTLINE.md"
        outline.write_text("- 论文载体：Word\n", encoding="utf8")
        self.cli(*check)
        self.assertIn("Word", self.cli("status", "--dir", self.root))

    def test_cumcm_sections(self):
        target = self.root.parent / "国赛"
        self.cli("init", "--name", "test", "--mode", "cumcm", "--tasks", "3", "--out", target)
        main = target / "paper/main.tex"
        text = main.read_text(encoding="utf8")
        self.assertEqual(text.count(r"\input{sections/q"), 3)
        main.write_text(text.replace(r"\input{sections/q3}", ""), encoding="utf8")
        self.assertIn("unlinked", self.cli("check", "--final", "--dir", target, code=1))
        before = main.read_bytes()
        (target / "paper/WRITING.md").unlink()
        self.cli("outline", "--init", "--dir", target)
        self.assertTrue((target / "paper/WRITING.md").is_file())
        self.assertEqual(main.read_bytes(), before)

    def test_preserve_team_edits(self):
        other = self.root.parent / "team"
        other.mkdir()
        rules = other / "AGENTS.md"
        rules.write_text("team", encoding="utf8")
        self.cli("init", "--name", "new", "--out", other, code=1)
        self.assertEqual(rules.read_bytes(), b"team")
        self.assertFalse((other / "LOCK.md").exists())
        stem = "three_r_stability_and_envelope"
        dest = self.root / "src/q1"
        script = dest / (stem + ".py")
        script.write_text("team", encoding="utf8")
        self.cli("pull", "all", "--to", self.root, "--task", "q1", "--force", code=1)
        self.assertEqual(list(dest.glob("*.py")), [script])
        self.assertEqual(script.read_bytes(), b"team")

    def test_stale_reviews(self):
        final = ("check", "--final", "--strict", "--dir", self.root)
        outline = self.root / "OUTLINE.md"
        with outline.open("a", encoding="utf8") as stream:
            stream.write("\n团队批注\n")
        for q in ("q1", "q2"):
            (self.root / f"results/{q}/metrics.json").write_text(json.dumps({"task":q,"value":10}))
            self.state(q, "FROZEN")
            section = self.root / f"paper/sections/{q}.tex"
            section.write_text("TODO")
            self.cli("review", q, "--dir", self.root, code=1)
            section.write_text("The result is 10.")
            self.cli("review", q, "--dir", self.root)
        self.assertIn("template placeholders", self.cli("check", "--final", "--dir", self.root, code=1))
        self.finish_main()
        self.cli(*final)
        section.write_text("Text revised.")
        self.assertIn("Q2 正文待复核", self.cli(*final, code=1))
        section.write_text("The result is 10.")
        self.metrics.write_text('{"task":"q1","value":11}')
        output = self.cli(*final, code=1)
        for q in ("Q1", "Q2"):
            self.assertIn(q + " 正文待复核", output)
        self.state("q1", "ACTIVE")
        text = outline.read_text(encoding="utf8")
        self.assertIn("团队批注", text)
        self.assertEqual(text.count("写作进度：待复核"), 2)
        self.metrics.write_text('{"task":"q1","value":10}')
        self.state("q1", "FROZEN")
        self.cli(*final, code=1)

    def test_missing_manuscript_and_word(self):
        paper = self.root / "paper"
        self.metrics.write_text('{"task":"q1","score":1}')
        self.state("q1", "FROZEN")
        (paper / "main.tex").unlink()
        (paper / "sections").rename(paper / "archive")
        check = ("check", "--dir", self.root, "--final", "--strict")
        self.assertIn("main_missing", self.cli(*check, code=1))
        outline = self.root / "OUTLINE.md"
        outline.write_text(outline.read_text(encoding="utf8").replace("LaTeX","Word"), encoding="utf8")
        self.assertIn("word_missing", self.cli(*check, code=1))
        doc = paper / "main.docx"
        doc.write_bytes(b"invalid")
        self.assertIn("word_invalid", self.cli(*check, code=1))
        with zipfile.ZipFile(doc, "w") as z:
            z.writestr("word/document.xml", "<document><t>Result 1.</t></document>")
        self.cli("review", "q1", "--dir", self.root)
        self.assertNotIn("Q1 ", self.cli(*check, code=1))

    def test_cross_import(self):
        self.metrics.write_text('{"task":"q1","v":12}', encoding="utf8")
        src = "from src import q2"
        self.assertEqual(self.guard("src/q1/model.py", src), "deny")
        (self.root / "src/q1/model.py").write_text(src, encoding="utf8")
        self.assertIn("Cross-task import", self.state("q1", "FROZEN", 1))


if __name__ == "__main__":
    unittest.main()
