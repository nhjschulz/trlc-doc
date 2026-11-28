# trlcdoc

[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](https://github.com/nhjschulz/trlc-doc/blob/main/LICENSE)
[![PyPI](https://img.shields.io/pypi/v/trlcdoc)](https://pypi.org/project/trlcdoc/)
[![Tests](https://github.com/nhjschulz/trlc-doc/actions/workflows/test.yml/badge.svg)](https://github.com/nhjschulz/trlc-doc/actions/workflows/test.yml)
[![Docs](https://github.com/nhjschulz/trlc-doc/actions/workflows/pages.yaml/badge.svg?branch=main)](https://nhjschulz.github.io/trlc-doc/)
[![Project Status: Active](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

Configurable documentation tooling for TRLC based projects.

trlcdoc converts [TRLC](https://github.com/bmw-software-engineering/trlc)
requirements, test results and [LOBSTER](https://github.com/bmw-software-engineering/lobster)
trace reports into a static project documentation web site. A `trlcdoc.yaml`
configuration file in the project root defines what to process.

The following 6 minute video gives you a quick overview of what trlcdoc offers:

![trlcdoc overview video](https://raw.githubusercontent.com/nhjschulz/trlc-doc/main/trlcdoc-video.webp)
▶ [Watch the overview video on YouTube](https://www.youtube.com/watch?v=_ZVOgigi_ws) (6 min, AI generated)

Status: beta. The configuration may still change incompatibly before 1.0.0.

- **Documentation:** <https://nhjschulz.github.io/trlc-doc/>
- **Source code:** <https://github.com/nhjschulz/trlc-doc>

## Installation

```bash
pip install trlcdoc
```

The HTML site needs a Java runtime for PlantUML, and
[Graphviz](https://graphviz.org) for all diagrams except sequence diagrams and
for the tracing policy diagram of the tracing report. Tracing C/C++ code needs
[doxygen](https://www.doxygen.nl). All of them must be on the `PATH`; trlcdoc
stops with an error if a step needs a missing tool.

## Usage

```bash
trlcdoc                             # all steps, uses ./trlcdoc.yaml (or a parent folder)
trlcdoc tests trace                 # selected steps only
trlcdoc clean all                   # fresh full build
trlcdoc -c other.yaml check         # validate a configuration
```

A minimal `trlcdoc.yaml` that converts one folder of TRLC requirements into an
HTML site in `build/trlcdoc/html`:

```yaml
project:
  name: example
  author: Jane Doe
  copyright: "2026, Jane Doe"

paths:
  trlc_model: trlc/model

documents:
  - id: sw_requirements
    title: SW Requirements
    type: trlc
    source: trlc/swe-req
    pytrlcconverter:
      converter:
        rst: builtin:req2rst.py
```

## Configuration schema

Editors with YAML language support validate the configuration against the
published JSON schema. Use the copy matching your trlcdoc release, here for
version 0.7.0:

```yaml
# yaml-language-server: $schema=https://nhjschulz.github.io/trlc-doc/schema/V0.7.0/trlcdoc.schema.json
```

The [configuration reference](https://nhjschulz.github.io/trlc-doc/configuration.html)
explains every section and key.

## License

GPL-3.0-or-later
