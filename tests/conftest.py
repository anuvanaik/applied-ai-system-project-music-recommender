"""Shared pytest configuration.

Ensures the project root is on sys.path so `import src...` works
regardless of which directory pytest is invoked from.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
