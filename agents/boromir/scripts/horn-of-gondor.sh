#!/bin/bash
# Boromir Horn of Gondor
# Triggered by Gandalf to request verification for a change.
# Runs the test suites of the project in the current directory.
# Exit: 0 all suites passed | 1 a suite failed | 2 nothing was verified

if [ -z "$1" ]; then
    echo "Boromir: No context provided. The Horn of Gondor remains silent."
    exit 2
fi

echo "Boromir: Receiving call from Gandalf..."
echo "Change context: $1"
echo "Project: $PWD"

ran=0
failed=0

run_suite() {
    echo "Boromir: Running: $*"
    ran=$((ran + 1))
    if "$@"; then
        return
    fi
    failed=$((failed + 1))
}

# Python / pytest
if [ -f pytest.ini ] || [ -f conftest.py ] ||
    grep -qs '\[tool\.pytest' pyproject.toml ||
    grep -qs '\[tool:pytest\]' setup.cfg ||
    compgen -G 'test_*.py' >/dev/null || compgen -G 'tests/*.py' >/dev/null; then
    if [ -x .venv/bin/python ]; then
        run_suite .venv/bin/python -m pytest
    else
        run_suite python3 -m pytest
    fi
fi

# Node / package.json "test" script
if [ -f package.json ]; then
    test_script=$(node -p 'require("./package.json").scripts?.test ?? ""') || {
        echo "Boromir: could not read package.json."
        exit 1
    }
    if [ -n "$test_script" ] && [[ "$test_script" != *"no test specified"* ]]; then
        pm=npm
        [ -f pnpm-lock.yaml ] && pm=pnpm
        [ -f yarn.lock ] && pm=yarn
        # CI=true keeps vitest/jest out of watch mode, which only happens on a terminal;
        # elsewhere leave it unset so reporters keep showing progress
        if [ -t 0 ]; then
            run_suite env CI=true "$pm" test
        else
            run_suite "$pm" test </dev/null
        fi
    fi
fi

if [ "$ran" -eq 0 ]; then
    echo "Boromir: NOT VERIFIED. No test suite found in $PWD."
    exit 2
fi

if [ "$failed" -gt 0 ]; then
    echo "Boromir: FAILED. $failed of $ran suite(s) failed."
    exit 1
fi

echo "Boromir: PASSED. $ran suite(s)."
