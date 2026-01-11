#!/usr/bin/env bash
# Helper script to run tests with proper Python environment
# This works around Cursor's APPIMAGE environment variable issue

cd "$(dirname "$0")"

# Unset Cursor-related environment variables
unset APPIMAGE
unset APPDIR
unset LD_LIBRARY_PATH

# Set Python path
export PYTHONPATH="$(pwd):$PYTHONPATH"

# Activate venv
source venv/bin/activate

# Run pytest with all arguments passed to this script
exec python -m pytest "$@"

