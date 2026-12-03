#!/bin/sh
set -eu

test_installed_command_checks_the_project() (
    repo=$(pwd)
    work=$(mktemp -d)
    trap 'rm -rf "$work"' EXIT
    # This sample project has no Git checkout, even when its installer is tested in PR CI.
    unset PYTHONPATH GITHUB_EVENT_NAME GITHUB_EVENT_PATH GITHUB_BASE_REF GITHUB_REF
    export PIP_NO_INDEX=1 PIP_FIND_LINKS="$2" PIP_DISABLE_PIP_VERSION_CHECK=1

    "$1" -c 'import sys; print(sys.version); assert sys.version_info[:2] == (3, 9)'
    "$1" -m venv "$work/venv"
    "$work/venv/bin/python" -m pip install "$repo"

    mkdir "$work/project"
    cd "$work/project"
    cp -R "$repo/contracts" "$repo/tests" .
    command="$work/venv/bin/wirth"
    "$command" validate > result
    grep -F 'contract structure valid' result

    mv contracts "$work/"
    if "$command" validate > result 2>&1; then
        echo 'Wirth accepted a project with no contracts' >&2
        exit 1
    fi
    grep -Fx 'no contracts found in contracts/' result
)

test_installed_command_checks_the_project "$@"
