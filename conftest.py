import os, sys
for d in ("kuwait", "bahrain", "monaco_eu"):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), d))
