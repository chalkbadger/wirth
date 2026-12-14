import ast
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from .validate import PYTHON_SOURCE_ERRORS, _definition_lines, validate


def _testcases(root):
    if root.tag == "testsuite":
        suites = [root]
    elif root.tag == "testsuites":
        suites = root.findall("testsuite")
    else:
        raise ValueError("expected a JUnit testsuite or testsuites root")
    while suites:
        suite = suites.pop()
        yield from suite.findall("testcase")
        suites.extend(suite.findall("testsuite"))


def _outcomes(case):
    markers = {child.tag for child in case}
    outcomes = set()
    for tag, outcome in (("failure", "failed"), ("error", "errored"), ("skipped", "skipped")):
        if tag in markers:
            outcomes.add(outcome)
    if case.get("status") == "notrun" or case.get("result") in {"skipped", "suppressed"}:
        outcomes.add("skipped")
    # Unrecognized result data cannot establish that this citation ran successfully.
    if (markers - {"failure", "error", "skipped", "system-out", "system-err", "properties"}
            or case.get("status") not in {None, "run", "notrun"}
            or case.get("result") not in {None, "completed", "skipped", "suppressed"}):
        outcomes.add("unrecognized outcome")
    return outcomes or {"passed"}


def _citation_name(path, reported_name):
    # pytest xunit1 appends the parameter ID in brackets to the Python function name.
    if path.endswith(".py") and reported_name.endswith("]"):
        return reported_name.partition("[")[0]
    return reported_name


def _ambiguous_definition(path, name, source):
    if not path.endswith(".py") or source.count(name.encode()) < 2:
        return False
    # A helper inside a function or text in a string is not a second test.
    def count(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return int(node.name == name)
        return sum(count(child) for child in ast.iter_child_nodes(node))

    try:
        return count(ast.parse(source)) > 1
    except (SyntaxError, ValueError):
        # Older Python can tokenize generic headers even when it cannot parse them.
        lines = _definition_lines(path, source, name)
        try:
            next(lines, None)
            return next(lines, None) is not None
        except PYTHON_SOURCE_ERRORS:
            # The unread portion may contain another definition of the same name.
            return True


def check(reports):
    citations = {}
    ambiguous = set()

    def collect(path, name, location, source):
        key = (path, name)
        if key not in citations and _ambiguous_definition(path, name, source):
            ambiguous.add(key)
        citations.setdefault(key, []).append(location)

    errors = validate(collect)
    if errors:
        print(*errors, sep="\n", file=sys.stderr)
        return 1

    results = {key: set() for key in citations}
    for report in reports:
        # Runners may prefix class labels differently in each report.
        classes = {}
        try:
            if not Path(report).is_file():
                raise ValueError("expected a readable report file")
            has_path = False
            for case in _testcases(ET.parse(report).getroot()):
                path = case.get("file", "")
                if path.strip():
                    has_path = True
                name = case.get("name", "")
                if not name.strip():
                    raise ValueError("JUnit testcase has no name")
                citation_name = _citation_name(path, name)
                key = (path, citation_name)
                if key in results:
                    for outcome in _outcomes(case):
                        if citation_name != name and outcome not in {"passed", "skipped"}:
                            outcome = f"{name} {outcome}"
                        results[key].add(outcome)
                    classname = case.get("classname")
                    if classname and classes.setdefault(key, classname) != classname:
                        ambiguous.add(key)
                elif not path.strip():
                    problems = _outcomes(case) - {"passed", "skipped"}
                    for key in results:
                        if problems and _citation_name(key[0], name) == key[1]:
                            prefix = f"{name} " if key[1] != name else ""
                            reason = ", ".join(prefix + outcome for outcome in sorted(problems))
                            results[key].add(f"{report}: {reason} result without a file path")
            if not has_path:
                raise ValueError("no JUnit test cases with a file path")
        except (OSError, ValueError, LookupError, ET.ParseError) as exc:
            errors.append(f"{report}: {exc}")

    for (path, name), outcomes in results.items():
        problems = outcomes - {"passed", "skipped"}
        if "passed" in outcomes and (path, name) in ambiguous:
            problems.add("ambiguous test identity")
        if not problems and "passed" in outcomes:
            continue
        reason = ", ".join(sorted(problems or outcomes)) or "missing from reports"
        for location in citations[path, name]:
            errors.append(f"{location}: {path}::{name}: {reason}")
    if errors:
        print(*errors, sep="\n", file=sys.stderr)
        return 1
    count = len(citations)
    noun = "test" if count == 1 else "tests"
    print(f"{count} distinct cited {noun} passed; evidence adequacy was not assessed")
    return 0
