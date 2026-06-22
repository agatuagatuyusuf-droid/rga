"""Runtime platform detection and compatibility utilities.

This module provides a centralized platform abstraction layer so that
Windows-only features can be safely degraded on macOS/Linux without
causing ImportError crashes.

Usage:
    from core.platform.runtime import is_macos, is_windows, safe_import

    if is_macos():
        # macOS-specific code

    win32com = safe_import('win32com.client')
    if win32com is None:
        # Feature not available on this platform
"""

import sys
import importlib
import warnings
from typing import Optional, Callable


# ---------------------------------------------------------------------------
# Platform Detection
# ---------------------------------------------------------------------------

def current_platform() -> str:
    """Return the current platform name: 'windows', 'macos', 'linux', or 'unknown'."""
    system = sys.platform.lower()
    if system == 'win32' or system == 'cygwin':
        return 'windows'
    if system == 'darwin':
        return 'macos'
    if system.startswith('linux'):
        return 'linux'
    return 'unknown'


def is_windows() -> bool:
    """Return True if running on Windows."""
    return current_platform() == 'windows'


def is_macos() -> bool:
    """Return True if running on macOS."""
    return current_platform() == 'macos'


def is_linux() -> bool:
    """Return True if running on Linux."""
    return current_platform() == 'linux'


# ---------------------------------------------------------------------------
# Safe Import
# ---------------------------------------------------------------------------

def safe_import(module_name: str, package: Optional[str] = None) -> Optional:
    """Safely import a module, returning None if it's not available.

    This is the primary mechanism for handling Windows-only or optional
    dependencies without crashing on import.

    Args:
        module_name: The module to import (e.g., 'win32com.client').
        package: Optional package context for relative imports.

    Returns:
        The imported module, or None if import failed.
    """
    try:
        return importlib.import_module(module_name, package=package)
    except ImportError:
        return None
    except Exception:
        return None


def safe_import_from(module_name: str, names: list, package: Optional[str] = None) -> list:
    """Safely import specific names from a module.

    Each name that fails to import is replaced with None.

    Args:
        module_name: The module to import from.
        names: List of names to import from the module.
        package: Optional package context.

    Returns:
        List of imported objects or None for failed imports.
    """
    module = safe_import(module_name, package=package)
    if module is None:
        return [None] * len(names)

    results = []
    for name in names:
        try:
            results.append(getattr(module, name))
        except AttributeError:
            results.append(None)
    return results


# ---------------------------------------------------------------------------
# Platform Guards
# ---------------------------------------------------------------------------

def windows_only(func: Callable) -> Callable:
    """Decorator that makes a function Windows-only.

    On non-Windows platforms, calling the decorated function will raise a
    RuntimeError with a clear message instead of crashing with ImportError.

    Usage:
        @windows_only
        def open_word_document():
            # Windows-only COM automation code here
            ...
    """
    def wrapper(*args, **kwargs):
        if not is_windows():
            raise RuntimeError(
                f"'{func.__name__}' is only available on Windows. "
                f"Current platform: {current_platform()}"
            )
        return func(*args, **kwargs)
    return wrapper


def feature_unavailable_message(feature_name: str, platform_required: str = "Windows") -> str:
    """Return a standardized message for unavailable features.

    Args:
        feature_name: The name of the feature.
        platform_required: The platform that supports this feature.

    Returns:
        A user-facing message string.
    """
    return (
        f"'{feature_name}' is not available on {current_platform().capitalize()}. "
        f"This feature requires {platform_required}. "
        "Please use a Windows environment to access this functionality."
    )


# ---------------------------------------------------------------------------
# Platform-Specific Defaults
# ---------------------------------------------------------------------------

def default_host() -> str:
    """Return the default host for the current platform.

    On macOS, defaults to 127.0.0.1 for better security.
    On other platforms, defaults to 0.0.0.0.
    """
    if is_macos():
        return "127.0.0.1"
    return "0.0.0.0"


def default_port() -> int:
    """Return the default port for the service."""
    return 8000
