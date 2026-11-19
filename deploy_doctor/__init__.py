"""Deploy Doctor — explain a failed build/deploy log.

Reads a saved GitHub Actions or Vercel log, reports the failing step,
the cause class, the evidence lines and where to look. It explains;
it never edits code or redeploys.
"""

__version__ = "0.1.0"
