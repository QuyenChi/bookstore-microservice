"""
Utility helpers for the API Gateway.

DotDict wraps API JSON responses so Django templates can use dot-notation
attribute access identical to how they access Django model instances.

AllableList wraps Python lists to support `.all()` – matching queryset API
used throughout the existing templates (e.g. `book.authors.all`).
"""
import requests as _requests
from django.conf import settings
from django.utils import timezone as _tz
from datetime import datetime as _dt, date as _date
import re as _re


# ─── date/datetime auto-parsing ───────────────────────────────────────────────

_ISO_DATETIME_RE = _re.compile(
    r'^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}')
_ISO_DATE_RE = _re.compile(r'^\d{4}-\d{2}-\d{2}$')


def _try_parse_date(value):
    """Try to parse ISO date/datetime strings; return original value on failure."""
    if not isinstance(value, str):
        return value
    if _ISO_DATETIME_RE.match(value):
        try:
            # Strip trailing Z or +00:00 for fromisoformat compatibility
            clean = value.rstrip('Z').split('+')[0].split('.')[0]
            return _dt.fromisoformat(clean)
        except (ValueError, AttributeError):
            pass
    if _ISO_DATE_RE.match(value):
        try:
            return _date.fromisoformat(value)
        except (ValueError, AttributeError):
            pass
    return value


# ─── Proxy helpers ────────────────────────────────────────────────────────────

class AllableList(list):
    """A list that also has an .all() method (mimics Django queryset)."""
    def all(self):
        return self

    def exists(self):
        return len(self) > 0

    def count(self):
        return len(self)


class DotDict:
    """
    Recursively converts a dict into an object whose keys are accessible via
    dot notation (attribute access).  Lists are wrapped in AllableList so that
    template tags like ``{% for author in book.authors.all %}`` work.
    Date/datetime strings are auto-parsed so ``|date`` filters work.
    """

    def __init__(self, data: dict):
        for key, value in data.items():
            setattr(self, key, DotDict._wrap(value))

    @classmethod
    def _wrap(cls, value):
        if isinstance(value, dict):
            return cls(value)
        if isinstance(value, list):
            wrapped = AllableList(cls._wrap(v) for v in value)
            return wrapped
        return _try_parse_date(value)

    def __str__(self):
        # Needed so templates that do {{ author }} get a sensible string
        for attr in ('name', 'title', 'username', 'format_type'):
            if hasattr(self, attr):
                return str(getattr(self, attr))
        return super().__str__()

    def __bool__(self):
        return True

    # ── queryset-compatible helpers ──
    def all(self):
        return AllableList()

    def exists(self):
        return True


def wrap(data):
    """Convert raw API data (dict or list) to DotDict/AllableList."""
    if isinstance(data, dict):
        return DotDict(data)
    if isinstance(data, list):
        return AllableList(DotDict(item) if isinstance(item, dict) else item for item in data)
    return data


# ─── GatewayUser ──────────────────────────────────────────────────────────────

class _Profile:
    """Truthy object that also exposes a few commonly used attributes."""
    def __init__(self, data: dict):
        self._data = data
        for key, value in data.items():
            setattr(self, key, value)

    def __bool__(self):
        return True


class GatewayUser:
    """
    Mimics django.contrib.auth.models.User for use in templates.
    Populated from the session data stored at login.
    """

    def __init__(self, session_data: dict):
        self._data = session_data
        self.is_authenticated = True
        self.username = session_data.get('username', '')
        self.email = session_data.get('email', '')
        self.first_name = session_data.get('first_name', '')
        self.last_name = session_data.get('last_name', '')
        role = session_data.get('role', '')

        if role == 'customer':
            self.customer_profile = _Profile(session_data)
            self.employee_profile = None
        elif role == 'employee':
            self.employee_profile = _Profile(session_data)
            self.customer_profile = None
        else:
            self.customer_profile = None
            self.employee_profile = None

    def __bool__(self):
        return True


class AnonymousGatewayUser:
    is_authenticated = False
    username = ''
    customer_profile = None
    employee_profile = None

    def __bool__(self):
        return False


# ─── Service helpers ──────────────────────────────────────────────────────────

def service_get(url, params=None, timeout=5):
    try:
        r = _requests.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def service_post(url, json=None, timeout=5):
    try:
        r = _requests.post(url, json=json, timeout=timeout)
        return r.json(), r.status_code
    except Exception:
        return None, 503


def service_put(url, json=None, timeout=5):
    try:
        r = _requests.put(url, json=json, timeout=timeout)
        return r.json(), r.status_code
    except Exception:
        return None, 503


def service_patch(url, json=None, timeout=5):
    try:
        r = _requests.patch(url, json=json, timeout=timeout)
        return r.json(), r.status_code
    except Exception:
        return None, 503


def service_delete(url, timeout=5):
    try:
        r = _requests.delete(url, timeout=timeout)
        return r.status_code
    except Exception:
        return 503
