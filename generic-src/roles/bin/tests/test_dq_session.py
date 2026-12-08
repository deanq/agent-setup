"""Tests for dq-session. Run: python3 -B ~/.claude/roles/bin/tests/test_dq_session.py"""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "dq-session"

ROSTER = {
    "REL": {
        "agent": "role-rel",
        "cwd": "/work/myproject",
        "model": "sonnet",
        "effort": "medium",
        "autocompact": "100k",
        "prompt": "Run your start steps.",
    }
}


def load_script():
    loader = importlib.machinery.SourceFileLoader("dq_session", str(SCRIPT))
    spec = importlib.util.spec_from_loader("dq_session", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class FakeClaude:
    """Stands in for the claude CLI: records each command and returns canned output."""

    def __init__(self, agents=(), launch_out="backgrounded · abc12345 · REL\n", stop_rc=0):
        self.agents = list(agents)
        self.launch_out = launch_out
        self.stop_rc = stop_rc
        self.calls = []

    def __call__(self, argv, cwd=None):
        self.calls.append((argv, cwd))
        if argv[:3] == ["claude", "agents", "--json"]:
            return 0, json.dumps(self.agents)
        if "--bg" in argv:
            return 0, self.launch_out
        if argv[1] == "stop":
            return self.stop_rc, ""
        return 0, ""

    def launches(self):
        return [call for call in self.calls if "--bg" in call[0]]


class DqSessionCase(unittest.TestCase):
    def setUp(self):
        self.dq = load_script()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.roster = pathlib.Path(tmp.name) / "roster.json"
        self.ledger = pathlib.Path(tmp.name) / "started.json"
        self.topics = pathlib.Path(tmp.name) / "topics"
        self.topics.mkdir()
        self.roster.write_text(json.dumps(ROSTER))

    def run_cli(self, args, claude):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = self.dq.main(args, run=claude, roster_path=self.roster,
                                ledger_path=self.ledger, topics_dir=self.topics)
        return code, out.getvalue()

    def write_topic(self, name, frontmatter=None):
        fields = {"cwd": "/work/myproject", "model": "opus", "effort": "medium", "autocompact": "200k"}
        if frontmatter is not None:
            fields = frontmatter
        head = "".join(f"{key}: {value}\n" for key, value in fields.items())
        path = self.topics / f"{name}.md"
        path.write_text(f"---\n{head}---\n\n# {name}: test topic\n\n## Owns\n- TICKET: thing\n")
        return path

    def read_ledger(self):
        return json.loads(self.ledger.read_text()) if self.ledger.exists() else {}


class StartTests(DqSessionCase):
    def test_launches_background_session_with_roster_settings(self):
        claude = FakeClaude()
        code, _ = self.run_cli(["start", "REL"], claude)
        self.assertEqual(code, 0)
        self.assertEqual(
            claude.launches(),
            [(
                ["claude", "--bg", "-n", "REL", "--agent", "role-rel", "--model", "sonnet",
                 "--effort", "medium", "--autocompact", "100k", "Run your start steps."],
                "/work/myproject",
            )],
        )

    def test_records_session_id_in_ledger(self):
        self.run_cli(["start", "REL"], FakeClaude())
        self.assertEqual(self.read_ledger()["REL"]["id"], "abc12345")

    def test_refuses_when_name_is_already_live(self):
        claude = FakeClaude(agents=[{"name": "REL", "kind": "interactive", "pid": 18164}])
        code, out = self.run_cli(["start", "REL"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(claude.launches(), [])
        self.assertIn("already live", out)

    def test_ignores_stale_entry_that_has_no_process(self):
        claude = FakeClaude(agents=[{"name": "REL", "kind": "background", "state": "blocked"}])
        code, _ = self.run_cli(["start", "REL"], claude)
        self.assertEqual(code, 0)
        self.assertEqual(len(claude.launches()), 1)

    def test_refuses_role_missing_from_roster(self):
        claude = FakeClaude()
        code, out = self.run_cli(["start", "PR"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(claude.launches(), [])
        self.assertIn("not in the roster", out)

    def test_fails_loudly_when_launch_output_has_no_session_id(self):
        claude = FakeClaude(launch_out="something unexpected\n")
        code, out = self.run_cli(["start", "REL"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.read_ledger(), {})
        self.assertIn("something unexpected", out)


class StopTests(DqSessionCase):
    def seed_ledger(self):
        self.ledger.write_text(json.dumps({"REL": {"id": "abc12345", "started_at": "2026-11-17T06:00:00"}}))

    def test_stops_then_removes_a_session_dq_started(self):
        self.seed_ledger()
        claude = FakeClaude()
        code, _ = self.run_cli(["stop", "REL"], claude)
        self.assertEqual(code, 0)
        self.assertEqual([call[0] for call in claude.calls],
                         [["claude", "stop", "abc12345"], ["claude", "rm", "abc12345"]])

    def test_forgets_the_session_once_stopped(self):
        self.seed_ledger()
        self.run_cli(["stop", "REL"], FakeClaude())
        self.assertNotIn("REL", self.read_ledger())

    def test_refuses_a_session_dq_did_not_start(self):
        claude = FakeClaude(agents=[{"name": "SEARCH", "kind": "interactive", "pid": 81128}])
        code, out = self.run_cli(["stop", "SEARCH"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(claude.calls, [])
        self.assertIn("not started by DQ", out)

    def test_keeps_the_ledger_entry_when_stop_fails(self):
        self.seed_ledger()
        claude = FakeClaude(stop_rc=1)
        code, _ = self.run_cli(["stop", "REL"], claude)
        self.assertNotEqual(code, 0)
        self.assertIn("REL", self.read_ledger())
        self.assertEqual([call[0][1] for call in claude.calls], ["stop"])


class ListTests(DqSessionCase):
    def test_shows_each_started_session_and_whether_it_is_live(self):
        self.ledger.write_text(json.dumps({
            "REL": {"id": "abc12345", "started_at": "2026-11-17T06:00:00"},
            "PR": {"id": "def67890", "started_at": "2026-11-17T06:00:05"},
        }))
        claude = FakeClaude(agents=[{"name": "REL", "kind": "background", "pid": 4242}])
        code, out = self.run_cli(["list"], claude)
        self.assertEqual(code, 0)
        self.assertIn("REL\tabc12345\tlive", out)
        self.assertIn("PR\tdef67890\tnot running", out)


class TopicTests(DqSessionCase):
    def test_starts_a_topic_from_its_file_with_full_tools(self):
        self.write_topic("AUTH")
        claude = FakeClaude(launch_out="backgrounded · feed1234 · AUTH\n")
        code, _ = self.run_cli(["start", "AUTH"], claude)
        self.assertEqual(code, 0)
        argv, cwd = claude.launches()[0]
        self.assertEqual(argv[:10], ["claude", "--bg", "-n", "AUTH", "--model", "opus",
                                     "--effort", "medium", "--autocompact", "200k"])
        self.assertNotIn("--agent", argv)
        self.assertEqual(cwd, "/work/myproject")

    def test_topic_prompt_points_the_session_at_its_file(self):
        path = self.write_topic("AUTH")
        claude = FakeClaude(launch_out="backgrounded · feed1234 · AUTH\n")
        self.run_cli(["start", "AUTH"], claude)
        self.assertIn(str(path), claude.launches()[0][0][-1])

    def test_records_a_started_topic_so_it_can_be_stopped(self):
        self.write_topic("AUTH")
        self.run_cli(["start", "AUTH"], FakeClaude(launch_out="backgrounded · feed1234 · AUTH\n"))
        self.assertEqual(self.read_ledger()["AUTH"]["id"], "feed1234")

    def test_roster_role_wins_over_a_topic_file_of_the_same_name(self):
        self.write_topic("REL")
        claude = FakeClaude()
        self.run_cli(["start", "REL"], claude)
        self.assertIn("--agent", claude.launches()[0][0])

    def test_refuses_a_topic_file_that_lacks_a_setting(self):
        self.write_topic("AUTH", frontmatter={"cwd": "/work/myproject", "model": "opus"})
        claude = FakeClaude()
        code, out = self.run_cli(["start", "AUTH"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(claude.launches(), [])
        self.assertIn("effort", out)

    def test_refuses_the_template_file(self):
        self.write_topic("_template")
        claude = FakeClaude()
        code, _ = self.run_cli(["start", "_template"], claude)
        self.assertNotEqual(code, 0)
        self.assertEqual(claude.launches(), [])

    def test_topics_lists_each_topic_file_and_whether_a_session_is_live(self):
        self.write_topic("AUTH")
        self.write_topic("BILLING")
        self.write_topic("_template")
        claude = FakeClaude(agents=[{"name": "BILLING", "kind": "background", "pid": 7}])
        code, out = self.run_cli(["topics"], claude)
        self.assertEqual(code, 0)
        self.assertIn("AUTH\tparked", out)
        self.assertIn("BILLING\tlive", out)
        self.assertNotIn("_template", out)


if __name__ == "__main__":
    unittest.main()
