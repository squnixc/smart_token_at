try:
    from importlib.metadata import version
except ImportError:
    from importlib_metadata import version

__version__ = "0.0.0-local"

try:
    __version__ = version("pyntelope")
except Exception:
    pass