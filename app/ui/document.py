"""Use the same WebView document in development and in the sealed build."""
import sys

if getattr(sys, "frozen", False):
    from sgr_embedded_ui import HTML_UI
else:
    from tools.ui_bundle import render_ui

    HTML_UI = render_ui()
