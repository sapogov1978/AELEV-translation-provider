#!/bin/sh

set -eu

repository_root=$(git rev-parse --show-toplevel)
cd "$repository_root"
git config --local core.hooksPath .githooks
echo "Installed Translation Provider pre-commit hook."
