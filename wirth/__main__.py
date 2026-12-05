import argparse
import sys

from .reports import check
from .skip_base import default_comparison
from .skips import new_skip_errors
from .validate import validate


def main():
    parser = argparse.ArgumentParser(description="Validate contracts or check cited tests against JUnit XML reports.")
    parser.add_argument("command", choices=["validate", "check"])
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--no-skip-check", action="store_true", help="validate contracts only")
    options.add_argument("--base", metavar="REVISION", help="check for Python tests newly skipped since REVISION")
    parser.add_argument("reports", nargs="*", metavar="REPORT", help="JUnit XML reports for check")
    args = parser.parse_args()
    if args.command == "check":
        if args.base is not None or args.no_skip_check:
            parser.error("--base and --no-skip-check apply only to validate")
        if not args.reports:
            parser.error("check requires at least one JUnit XML report")
        return check(args.reports)
    if args.reports:
        parser.error("validate does not take report paths")
    errors = validate()
    base = args.base
    scope = None
    if args.no_skip_check:
        scope = "skip comparison not run: --no-skip-check"
    elif base is None:
        try:
            base, scope = default_comparison()
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
    if base is not None:
        errors.extend(new_skip_errors(base))
    if errors:
        if scope:
            errors.insert(0, scope)
        print(*errors, sep="\n", file=sys.stderr)
        return 1
    if scope:
        print(scope)
    if base is not None:
        print(f"no new supported Python skip decorators disabled tests since {base}")
    print("contract structure valid; checks were not run and evidence adequacy was not assessed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
