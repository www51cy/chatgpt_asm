"""Historical import path; implementation is u1r.resources."""
import importlib
import sys
sys.modules[__name__] = importlib.import_module("u1r.resources")
