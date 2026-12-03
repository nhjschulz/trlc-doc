"""Generic Sphinx configuration of trlcdoc.

All project specific values are read from trlcdoc_settings.json, which
trlcdoc writes next to this file from the project configuration.

"""

# *******************************************************************************
# Copyright (c) NewTec GmbH 2026   -   www.newtec.de
# *******************************************************************************

# Imports **********************************************************************

import json
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from docutils import nodes
from sphinx.errors import ConfigError

from trlcdoc.log import TRACE

# pylint: disable=invalid-name,redefined-builtin,exec-used

# Variables ********************************************************************

# Sphinx executes this file in its own namespace, so the logger is named explicitly.
_LOG = logging.getLogger("trlcdoc.sphinx.conf")

_SETTINGS = json.loads((Path(__file__).parent / "trlcdoc_settings.json").read_text(encoding="utf-8"))

# Project root, for the paths in the project specific Sphinx configuration file
# (option 'html: conf:' in trlcdoc.yaml), which is executed at the end of this file.
PROJECT_ROOT = Path(_SETTINGS["project_root"])

project = _SETTINGS["project"]
copyright = _SETTINGS["copyright"]
author = _SETTINGS["author"]
# The version follows the project name in the HTML title: '<project> <release> documentation'.
if _SETTINGS.get("version"):
    version = release = _SETTINGS["version"]

extensions = [
    "myst_parser",  # https://www.sphinx-doc.org/en/master/usage/markdown.html
    "sphinxcontrib.plantuml",  # https://github.com/sphinx-contrib/plantuml
    "trlcdoc.sphinx_links",  # relative links and images of Markdown pages
    *_SETTINGS["extensions"],
]

templates_path = ["_templates"]
exclude_patterns = []
source_suffix = [".rst", ".md"]

rst_prolog = """
.. include:: <s5defs.txt>

"""

myst_heading_anchors = 6

# Settings of the trlcdoc.sphinx_links extension.
trlcdoc_links = _SETTINGS["links"]

html_theme = _SETTINGS["theme"]
html_static_path = ["_static"]
if html_theme == "haiku":
    html_style = "custom.css"
if _SETTINGS["logo"]:
    html_logo = _SETTINGS["logo"]
if _SETTINGS["favicon"]:
    html_favicon = _SETTINGS["favicon"]
html_last_updated_fmt = "%b %d, %Y"

# PlantUML is provided by trlcdoc in the PLANTUML environment variable,
# either as path to plantuml.jar or as server URL.
_PLANTUML_ENV = os.getenv("PLANTUML")
if _PLANTUML_ENV is None:
    raise ConfigError("The environment variable PLANTUML is not defined.")
if urlparse(_PLANTUML_ENV).scheme in ["http", "https"]:
    # sphinxcontrib-plantuml can only run a command, which renders through the server.
    plantuml = [sys.executable, "-m", "trlcdoc.plantuml_client", _PLANTUML_ENV]
elif os.path.isfile(_PLANTUML_ENV):
    # Headless: on macOS, Java would otherwise start its graphical user interface support (Dock icon).
    plantuml = ["java", "-Djava.awt.headless=true", "-jar", _PLANTUML_ENV]
else:
    raise ConfigError(f"The environment variable PLANTUML points to a not existing file {_PLANTUML_ENV}.")

# Project specific additional configuration values.
globals().update(_SETTINGS["extra_conf"])

# Classes **********************************************************************

# Functions ********************************************************************


def _trlcdoc_setup(app: Any) -> None:
    # lobster-trace: SwRequirements.sw_req_html_site
    # lobster-trace: SwRequirements.sw_req_html_customization
    """Register the trlcdoc build hooks and the theme independent stylesheet.

    Args:
        app (Any): The Sphinx application.
    """
    # Not in html_css_files: a project Sphinx configuration may assign that list.
    app.add_css_file("trlcdoc.css")
    app.connect("builder-inited", _copy_dirs)
    # After the Sphinx title collector (priority 500), which takes the title from the first heading.
    app.connect("doctree-read", _page_title, priority=600)


def _page_title(app: Any, doctree: Any) -> None:
    # lobster-trace: SwRequirements.sw_req_documents
    """Use the configured title of a project page instead of its first heading.

    The title is used in the table of contents, the navigation links and the browser title.
    The heading in the page itself is kept.

    Args:
        app (Any): The Sphinx application.
        doctree (Any): The doctree of the read page, unused.
    """
    del doctree
    docname = app.env.docname
    title = _SETTINGS["page_titles"].get(docname)
    if title is not None:
        old_title = app.env.titles[docname].astext() if docname in app.env.titles else ""
        _LOG.log(TRACE, "Page title of %s: %r replaced by %r", docname, old_title, title)
        app.env.titles[docname] = nodes.title(title, title)
        app.env.longtitles[docname] = nodes.title(title, title)
        # The table of contents entries are taken from the section tree of the page, its first
        # entry is the first heading.
        toc = app.env.tocs.get(docname)
        reference = next(toc.findall(nodes.reference), None) if toc is not None else None
        if reference is not None:
            del reference[:]
            reference += nodes.Text(title)


def _copy_dirs(app: Any) -> None:
    # lobster-trace: SwRequirements.sw_req_document_types
    """Copy the configured HTML folders, e.g. the coverage report, into the site.

    Args:
        app (Any): The Sphinx application.
    """
    for entry in _SETTINGS["copy_dirs"]:
        shutil.copytree(entry["source"], os.path.join(app.outdir, entry["destination"]), dirs_exist_ok=True)


# Main *************************************************************************

# The version control state, determined by trlcdoc. The footer text is a date format,
# so a '%' in a tag or branch name is escaped.
html_last_updated_fmt += _SETTINGS["build_info"].replace("%", "%%")

# The project specific configuration file may change all values above and define its own setup().
if _SETTINGS["conf"]:
    exec(compile(Path(_SETTINGS["conf"]).read_text(encoding="utf-8"), _SETTINGS["conf"], "exec"))
_PROJECT_SETUP = globals().get("setup")


def setup(app: Any) -> None:
    # lobster-trace: SwRequirements.sw_req_html_customization
    """Register the trlcdoc build hooks, then call the setup() of the project specific configuration.

    Args:
        app (Any): The Sphinx application.
    """
    _trlcdoc_setup(app)
    if _PROJECT_SETUP is not None:
        _PROJECT_SETUP(app)
