#!/usr/bin/env bash

set -u
failures=0
cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ ! -f venv/bin/activate ]]; then
  echo "Missing venv. Create it and install requirements.txt first." >&2
  exit 1
fi

source venv/bin/activate

run_test() {
  local name="$1"
  shift
  local start=$SECONDS

  echo "# Start: $name"
  if "$@"; then
    local elapsed=$((SECONDS - start))
    echo "# Pass: $name time=${elapsed}"
  else
    local status=$?
    local elapsed=$((SECONDS - start))
    echo "# Fail: $name time=${elapsed} exit=${status}"
    failures=$((failures + 1))
  fi
}

echo "# Echonos Tools checks"
run_test "install:uv" python -m pip install --upgrade uv
run_test "install:tools" python -m uv pip install --upgrade rich ruff pylint codespell ty pyright pyrefly pytest

echo "# Echonos Python checks"
run_test "lint:ruff" ruff check srv cli test
run_test "lint:pylint" pylint srv cli test
run_test "lint:codespell" codespell srv cli test
run_test "lint:ty" ty check
run_test "lint:pyright" pyright --project pyproject.toml
run_test "lint:pyrefly" pyrefly check
run_test "test:pytest" pytest -q test
run_test "test:compileall" python -m compileall -q cli srv test

if (( failures > 0 )); then
  echo "# Failed: ${failures} check(s)"
  exit 1
fi

echo "# All checks passed"
