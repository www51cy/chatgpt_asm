"""Historical import path; implementation is u1r.observe."""
import importlib
import sys
sys.modules[__name__] = importlib.import_module("u1r.observe")
