"""Dedicated reminder scheduler process; run as a singleton, separate from WSGI workers."""
import os
import time

os.environ['REVISE_RUN_REMINDER_SCHEDULER'] = '1'
import app  # noqa: E402,F401 - import starts the configured daemon scheduler thread


if __name__ == '__main__':
    while True:
        app.run_recovery_job_once()
        time.sleep(2)
