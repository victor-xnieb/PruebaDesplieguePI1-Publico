import os
import sys

from django.core.signals import request_started
from django.db.utils import OperationalError, ProgrammingError

from tasks.services.demo_data_service import ensure_academic_demo_data


_demo_data_loaded = False


def _auto_demo_data_enabled():
    env_value = os.getenv("AUTO_LOAD_DEMO_DATA", "true").strip().lower()
    if env_value in {"0", "false", "no"}:
        return False

    blocked_commands = {"test", "makemigrations", "migrate", "collectstatic"}
    return not any(command in sys.argv for command in blocked_commands)


def _ensure_demo_data_on_request(**kwargs):
    global _demo_data_loaded

    if _demo_data_loaded or not _auto_demo_data_enabled():
        return

    try:
        ensure_academic_demo_data(force_refresh=False)
    except (OperationalError, ProgrammingError):
        return

    _demo_data_loaded = True


def register_demo_data_hook():
    if not _auto_demo_data_enabled():
        return

    request_started.connect(
        _ensure_demo_data_on_request,
        dispatch_uid="tasks.auto_demo_data",
    )
