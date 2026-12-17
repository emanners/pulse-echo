#!/usr/bin/env python3
"""Tests for bin/task, the task ledger.

Standard library only, in keeping with the rest of the runtime. Each test runs
the real script as a subprocess against a throwaway project root, so what is
checked is the behaviour an agent sees: exit codes, printed routing, and the
JSON left on disk.

    python3 tests/test_task.py            # from the repo root
    python3 -m unittest discover tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = os.path.join(REPO, "bin", "task")

OWNER = "Sam Lee"          # PULSE_OWNER for every run
OWNER_ID = "sam-lee"       # the slug pulselib derives from it


class LedgerCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self._tmp.name)
        self.agents = os.path.join(self.root, "project", "AGENTS")
        self.tasks = os.path.join(self.agents, "tasks")
        self.dev_dir = os.path.join(self.root, "work", "dev")
        self.shared_dir = os.path.join(self.root, "work", "shared")
        for d in (self.agents, self.dev_dir, self.shared_dir):
            os.makedirs(d)
        registry = {"sessions": [
            {"name": "pm", "peer": "pm", "dir": self.shared_dir},
            {"name": "release", "peer": "release", "dir": self.shared_dir},
            {"name": "dev", "peer": "dev", "dir": self.dev_dir},
            # Registered but not addressable: no peer, so never a valid owner.
            {"name": "dormant", "dir": self.root},
        ]}
        with open(os.path.join(self.agents, "sessions.json"), "w") as f:
            json.dump(registry, f)

    def tearDown(self):
        self._tmp.cleanup()

    def run_task(self, *args, cwd=None, actor=None):
        # A minimal environment: no inherited PULSE_ROOT or TASK_ACTOR, and a
        # HOME inside the sandbox so ~/.config/pulse-echo/root is never read.
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": self.root,
            "PULSE_ROOT": self.root,
            "PULSE_OWNER": OWNER,
        }
        if actor:
            env["TASK_ACTOR"] = actor
        return subprocess.run(
            [sys.executable, TASK, *args],
            cwd=cwd or self.root, env=env,
            capture_output=True, text=True)

    def ok(self, *args, **kw):
        r = self.run_task(*args, **kw)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def load(self, tid):
        with open(os.path.join(self.tasks, f"{tid}.json")) as f:
            return json.load(f)

    def task_files(self):
        if not os.path.isdir(self.tasks):
            return []
        return sorted(f for f in os.listdir(self.tasks) if f.startswith("T-"))


class NewTask(LedgerCase):
    def test_new_dispatches_and_records_the_chain(self):
        r = self.ok("new", "Fix the login bug", "--to", "dev")
        t = self.load("T-0001")
        self.assertEqual(t["task"], "Fix the login bug")
        self.assertEqual(t["status"], "in-flight")
        self.assertEqual(t["owner"], "dev")
        self.assertEqual(t["from"], OWNER_ID)
        self.assertEqual(t["chain"], [OWNER_ID, "dev"])
        self.assertIn("T-0001", r.stdout)

    def test_ids_increment(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("new", "two", "--to", "pm")
        self.assertEqual(self.task_files(), ["T-0001.json", "T-0002.json"])

    def test_unknown_peer_is_refused_and_nothing_is_written(self):
        r = self.run_task("new", "Ship it", "--to", "nobody")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not an addressable peer", r.stderr)
        self.assertEqual(self.task_files(), [])

    def test_session_without_a_peer_is_not_a_valid_owner(self):
        r = self.run_task("new", "Ship it", "--to", "dormant")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.task_files(), [])

    def test_new_needs_a_recipient(self):
        r = self.run_task("new", "Ship it")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.task_files(), [])

    def test_new_needs_a_description(self):
        r = self.run_task("new", "--to", "dev")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.task_files(), [])

    def test_actor_is_recorded_as_the_dispatcher(self):
        self.ok("new", "Triage this", "--to", "dev", actor="pm")
        self.assertEqual(self.load("T-0001")["chain"], ["pm", "dev"])


class ReportingChain(LedgerCase):
    def test_done_reports_to_the_owner_when_they_dispatched(self):
        self.ok("new", "Fix the login bug", "--to", "dev")
        r = self.ok("done", "T-0001", "Fixed in 2 lines")
        self.assertIn(f"REPORT BACK TO: {OWNER_ID}", r.stdout)
        t = self.load("T-0001")
        self.assertEqual(t["status"], "done")
        self.assertEqual(t["report"], "Fixed in 2 lines")

    def test_done_reports_one_layer_up_not_to_the_top(self):
        # owner -> pm -> dev: dev's outcome goes to pm, who dispatched it.
        self.ok("new", "Fix the login bug", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        t = self.load("T-0001")
        self.assertEqual(t["chain"], [OWNER_ID, "pm", "dev"])
        self.assertEqual(t["owner"], "dev")
        r = self.ok("done", "T-0001", "Fixed")
        self.assertIn("REPORT BACK TO: pm", r.stdout)

    def test_dispatch_refuses_an_unknown_peer_and_leaves_the_task_alone(self):
        self.ok("new", "Fix the login bug", "--to", "pm")
        r = self.run_task("dispatch", "T-0001", "--to", "nobody")
        self.assertNotEqual(r.returncode, 0)
        t = self.load("T-0001")
        self.assertEqual(t["owner"], "pm")
        self.assertEqual(t["chain"], [OWNER_ID, "pm"])

    def test_history_keeps_every_step(self):
        self.ok("new", "Fix the login bug", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        self.ok("blocked", "T-0001", "Need the staging password")
        self.ok("done", "T-0001", "Fixed")
        what = [h["what"] for h in self.load("T-0001")["history"]]
        self.assertEqual(len(what), 4)
        self.assertTrue(what[2].startswith("blocked:"))
        self.assertTrue(what[3].startswith("done:"))


class DoneAndBlocked(LedgerCase):
    def setUp(self):
        super().setUp()
        self.ok("new", "Fix the login bug", "--to", "dev")

    def test_a_note_is_required(self):
        r = self.run_task("done", "T-0001")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.load("T-0001")["status"], "in-flight")

    def test_as_flag_is_never_taken_as_the_note(self):
        self.ok("done", "T-0001", "--as", "dev", "Fixed")
        self.assertEqual(self.load("T-0001")["report"], "Fixed")

    def test_as_flag_alone_does_not_count_as_a_note(self):
        r = self.run_task("done", "T-0001", "--as", "dev")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.load("T-0001")["status"], "in-flight")

    def test_unknown_flag_is_rejected(self):
        r = self.run_task("done", "T-0001", "Fixed", "--force")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.load("T-0001")["status"], "in-flight")

    def test_missing_task_is_an_error(self):
        r = self.run_task("done", "T-0099", "Fixed")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no such task", r.stderr)

    def test_blocked_is_recorded_with_what_it_needs(self):
        r = self.ok("blocked", "T-0001", "Need the staging password")
        t = self.load("T-0001")
        self.assertEqual(t["status"], "blocked")
        self.assertEqual(t["report"], "Need the staging password")
        self.assertIn("REPORT BACK TO", r.stdout)


class Status(LedgerCase):
    def test_exit_code_gates_on_blocked_work(self):
        self.ok("new", "one", "--to", "dev")
        self.assertEqual(self.run_task("status").returncode, 0)
        self.ok("blocked", "T-0001", "Need a decision")
        r = self.run_task("status")
        self.assertEqual(r.returncode, 1)
        self.assertIn("BLOCKED (1)", r.stdout)

    def test_counts_by_state(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("new", "two", "--to", "pm")
        self.ok("done", "T-0002", "Finished")
        r = self.ok("status")
        self.assertIn("BLOCKED (0)", r.stdout)
        self.assertIn("IN FLIGHT (1)", r.stdout)
        self.assertIn("DONE today (1)", r.stdout)

    def test_an_unreadable_task_file_does_not_take_the_board_down(self):
        self.ok("new", "one", "--to", "dev")
        with open(os.path.join(self.tasks, "T-0002.json"), "w") as f:
            f.write("{ not json")
        r = self.ok("status")
        self.assertIn("IN FLIGHT (1)", r.stdout)


class Mine(LedgerCase):
    def setUp(self):
        super().setUp()
        self.ok("new", "for dev", "--to", "dev")
        self.ok("new", "for pm", "--to", "pm")
        self.ok("new", "dev, finished", "--to", "dev")
        self.ok("done", "T-0003", "Finished")

    def test_lists_only_my_in_flight_tasks(self):
        r = self.ok("mine", "--as", "dev")
        self.assertIn("T-0001", r.stdout)
        self.assertNotIn("T-0002", r.stdout)
        self.assertNotIn("T-0003", r.stdout)

    def test_peer_is_inferred_from_the_directory(self):
        r = self.ok("mine", cwd=self.dev_dir)
        self.assertIn("inferred you are 'dev'", r.stdout)
        self.assertIn("T-0001", r.stdout)

    def test_a_shared_directory_is_ambiguous_and_says_so(self):
        r = self.run_task("mine", cwd=self.shared_dir)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pm", r.stderr)
        self.assertIn("release", r.stderr)

    def test_an_unregistered_directory_does_not_guess(self):
        r = self.run_task("mine", cwd=self.root)
        self.assertNotEqual(r.returncode, 0)


class Adopt(LedgerCase):
    def test_direct_work_is_recorded_so_it_still_surfaces(self):
        self.ok("adopt", "Poking at the paywall", actor="dev")
        t = self.load("T-0001")
        self.assertEqual(t["origin"], "direct")
        self.assertEqual(t["owner"], "dev")
        self.assertEqual(t["status"], "in-flight")

    def test_adopt_without_an_actor_is_unassigned_not_guessed(self):
        self.ok("adopt", "Poking at the paywall")
        self.assertIsNone(self.load("T-0001")["owner"])

    def test_adopt_refuses_an_unknown_peer(self):
        r = self.run_task("adopt", "Poking at the paywall", "--to", "nobody")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.task_files(), [])


class Digest(LedgerCase):
    def test_empty_ledger_is_all_clear(self):
        self.assertIn("All clear.", self.ok("digest").stdout)

    def test_in_flight_work_is_not_news(self):
        self.ok("new", "one", "--to", "dev")
        self.assertIn("All clear.", self.ok("digest").stdout)

    def test_blocked_task_the_owner_dispatched_is_a_decision(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("blocked", "T-0001", "Need the staging password")
        self.assertIn("1 decision waiting", self.ok("digest").stdout)

    def test_blocked_task_lower_down_is_an_update_not_a_decision(self):
        self.ok("new", "one", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        self.ok("blocked", "T-0001", "Waiting on the API team")
        out = self.ok("digest").stdout
        self.assertIn("1 update", out)
        self.assertNotIn("decision", out)

    def test_a_report_that_names_the_owner_is_a_decision_at_any_depth(self):
        self.ok("new", "one", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        self.ok("blocked", "T-0001", "Needs Sam Lee to choose the price")
        out = self.ok("digest").stdout
        self.assertIn("1 decision waiting", out)
        self.assertNotIn("update", out)

    def test_counts_are_pluralised(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("new", "two", "--to", "dev")
        self.ok("done", "T-0001", "Finished")
        self.ok("done", "T-0002", "Finished")
        self.assertIn("2 updates", self.ok("digest").stdout)

    def test_ack_clears_updates_but_never_a_waiting_decision(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("new", "two", "--to", "dev")
        self.ok("done", "T-0001", "Finished")
        self.ok("blocked", "T-0002", "Need the staging password")
        self.ok("digest", "--ack")
        out = self.ok("digest").stdout
        self.assertNotIn("update", out)
        self.assertIn("1 decision waiting", out)

    def test_show_lists_what_the_one_line_counts(self):
        self.ok("new", "Fix the login bug", "--to", "dev")
        self.ok("blocked", "T-0001", "Need the staging password")
        out = self.ok("digest", "--show").stdout
        self.assertIn("DECISIONS (1)", out)
        self.assertIn("T-0001", out)
        self.assertIn("Need the staging password", out)


class MissingTaskId(LedgerCase):
    """A command given no task id prints its usage, never a traceback."""

    def check(self, *args):
        r = self.run_task(*args)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage: task", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_show(self):
        self.check("show")

    def test_done(self):
        self.check("done")

    def test_blocked(self):
        self.check("blocked")

    def test_dispatch(self):
        self.check("dispatch")

    def test_a_flag_is_not_mistaken_for_an_id(self):
        self.check("dispatch", "--to", "dev")


class DigestOrdering(LedgerCase):
    """An outcome recorded after an acknowledgement is always news.

    Regression: stamps had one-second resolution and the digest compared with
    a strict greater-than, so an outcome landing in the same second as the ack
    was silently dropped and the owner was told "All clear."
    """

    def test_outcome_straight_after_an_ack_still_surfaces(self):
        self.ok("new", "one", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        # Repeat so the pair lands inside one clock second on any machine.
        for i in range(5):
            self.ok("digest", "--ack")
            self.ok("done", "T-0001", f"Finished, pass {i}")
            self.assertIn("1 update", self.ok("digest").stdout, f"pass {i}")

    def test_stamps_carry_sub_second_precision(self):
        self.ok("new", "one", "--to", "dev")
        self.ok("digest", "--ack")
        with open(os.path.join(self.tasks, ".digest-seen")) as f:
            self.assertIn(".", f.read().strip())
        self.assertIn(".", self.load("T-0001")["updated"])

    def test_tasks_stamped_before_the_change_still_sort(self):
        # A ledger written by the old code has whole-second stamps.
        self.ok("new", "one", "--to", "pm")
        self.ok("dispatch", "T-0001", "--to", "dev")
        self.ok("done", "T-0001", "Finished")
        t = self.load("T-0001")
        t["updated"] = t["updated"][:19]
        with open(os.path.join(self.tasks, "T-0001.json"), "w") as f:
            json.dump(t, f)
        self.assertIn("1 update", self.ok("digest").stdout)
        self.ok("digest", "--ack")
        self.assertIn("All clear.", self.ok("digest").stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
