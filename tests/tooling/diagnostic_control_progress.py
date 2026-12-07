"""Report completed diagnostics controls to the normal validation monitor."""

import os
import sys


def report_completed_control(group, count):
    if os.environ.get('PLEW_WATCH_EVENTS'):
        print(f'diagnostic-control: {group} completed={count}', file=sys.stderr, flush=True)
