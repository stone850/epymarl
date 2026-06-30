#!/usr/bin/env bash
set -euo pipefail

echo "Python:"
python --version

echo "Git:"
git rev-parse --short HEAD

echo "Repository status:"
git status --short

echo "Dependency matrix:"
echo "  Review docs/DEPENDENCY_MATRIX.md before installing environment packages."
