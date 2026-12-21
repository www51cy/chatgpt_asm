"""Historical import path; implementation is u1r.state."""
import importlib
import sys
sys.modules[__name__] = importlib.import_module("u1r.state")
