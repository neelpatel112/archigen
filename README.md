# 🏗️ archigen - Auto Architecture Diagrams from Python Code

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**Stop manually drawing architecture diagrams. Let archigen do it for you.**

## ✨ Features

- 🔍 **Auto-detect** imports and dependencies in any Python project
- 📊 **Generate** beautiful Mermaid diagrams instantly
- 🎯 **Layer detection** (presentation, domain, data, etc.)
- ⚠️ **Rule violation checking** for clean architecture
- 📦 **Export** to JSON for custom processing
- 🚀 **Lightning fast** — scans thousands of files in seconds
- 🎨 **Beautiful CLI** with colored output
## 📸 Screenshots

### Dependency Graph
![Dependency Graph](images/diagram.png)

### Scan Output
![Scan Output](images/scan-output.png)

### Layer Classification
![Layers](images/layers.png)

### Violation Detection
![Violations](images/violation.png)
## 🚀 Quick Start

```bash
# Install
pip install archigen

# Generate dependency diagram
archigen scan . --output diagram.md

# Show layer classification
archigen layers

# Check architecture rules
archigen check
