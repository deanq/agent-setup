"""Tests for work-hours. Run: python3 -B ~/.claude/roles/bin/tests/test_work_hours.py"""

import contextlib
import datetime as dt
import importlib.machinery
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "work-hours"

WEEKDAYS = [1, 2, 3, 4, 5]
FRIDAY_MID_MORNING = dt.datetime(2026, 12, 25, 10, 30)
FRIDAY = "2026-12-25"
EXIT_IN_WINDOW, EXIT_OUT, EXIT_BAD_CONFIG = 0, 1, 2


def load_script():
    loader = importlib.machinery.SourceFileLoader("work_hours", str(SCRIPT))
    spec = importlib.util.spec_from_loader("work_hours", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def frozen_clock(now):
    """A datetime class whose now() returns a fixed moment."""

    class Frozen(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(now.year, now.month, now.day, now.hour, now.minute)

    return Frozen


class WorkHoursCase(unittest.TestCase):
    def setUp(self):
        self.module = load_script()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.schedule = pathlib.Path(tmp.name) / "schedule.json"
        self.module.SCHEDULE = str(self.schedule)

    def run_at(self, now, schedule, *args):
        """Run main() at a fixed time. Returns (exit code, stdout, stderr)."""
        self.schedule.write_text(json.dumps(schedule))
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(self.module.dt, "datetime", frozen_clock(now)),
            mock.patch.object(self.module.sys, "argv", ["work-hours", *args]),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            try:
                code = self.module.main()
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue().strip(), err.getvalue().strip()


class HolidayTests(WorkHoursCase):
    def schedule_with(self, **extra):
        return {"days": WEEKDAYS, "start": "06:00", "end": "17:00", **extra}

    def test_weekday_inside_the_window_is_in_without_a_holidays_key(self):
        code, out, _ = self.run_at(FRIDAY_MID_MORNING, self.schedule_with())
        self.assertEqual((code, out), (EXIT_IN_WINDOW, "in"))

    def test_holiday_inside_the_window_is_out(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays=[FRIDAY])
        )
        self.assertEqual((code, out), (EXIT_OUT, "out"))

    def test_a_holiday_on_another_day_does_not_close_today(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays=["2026-12-24"])
        )
        self.assertEqual((code, out), (EXIT_IN_WINDOW, "in"))

    def test_holiday_is_out_for_a_scheduled_tick_too(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays=[FRIDAY]), "30"
        )
        self.assertEqual((code, out), (EXIT_OUT, "out"))

    def test_malformed_holiday_date_fails_loudly(self):
        code, out, err = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays=["25 Dec"])
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("bad", err)

    def test_holidays_that_are_not_a_list_fail_loudly(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays=FRIDAY)
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))

    def test_holidays_given_as_an_empty_string_fail_loudly(self):
        code, out, err = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays="")
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("holidays", err)

    def test_holidays_given_as_an_object_fail_loudly(self):
        code, out, err = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_with(holidays={FRIDAY: True})
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("holidays", err)


class CronLineTests(WorkHoursCase):
    SCHEDULE = {"days": WEEKDAYS, "start": "06:00", "end": "17:00"}

    def test_cron_line_for_a_valid_minute_list(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.SCHEDULE, "--cron", "4,19,34,49"
        )
        self.assertEqual((code, out), (EXIT_IN_WINDOW, "4,19,34,49 6-16 * * 1-5"))

    def test_cron_line_rejects_a_minute_above_59(self):
        code, out, err = self.run_at(FRIDAY_MID_MORNING, self.SCHEDULE, "--cron", "99")
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("minute", err)

    def test_cron_line_rejects_a_minute_list_that_is_not_numbers(self):
        code, out, err = self.run_at(
            FRIDAY_MID_MORNING, self.SCHEDULE, "--cron", "bogus"
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("minute", err)


class DaysTests(WorkHoursCase):
    def schedule_on(self, days):
        return {"days": days, "start": "06:00", "end": "17:00"}

    def test_a_day_number_of_zero_fails_loudly(self):
        code, out, err = self.run_at(FRIDAY_MID_MORNING, self.schedule_on([0]))
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("days", err)

    def test_a_day_number_above_seven_fails_loudly(self):
        code, out, err = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_on([1, 8]), "--cron", "5"
        )
        self.assertEqual((code, out), (EXIT_BAD_CONFIG, ""))
        self.assertIn("days", err)

    def test_sunday_as_seven_is_day_zero_in_the_cron_line(self):
        code, out, _ = self.run_at(
            FRIDAY_MID_MORNING, self.schedule_on([7]), "--cron", "5"
        )
        self.assertEqual((code, out), (EXIT_IN_WINDOW, "5 6-16 * * 0"))


if __name__ == "__main__":
    unittest.main()
