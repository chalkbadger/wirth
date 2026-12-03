import argparse
import sys

from .skips import new_skip_errors
from .validate import validate


def main():
    parser = argparse.ArgumentParser(description="Validate contract structure and check a change for new Python skips.")
    parser.add_argument("command", choices=["validate"])
    parser.add_argument("--base", metavar="REVISION", help="check for Python tests newly skipped since REVISION")
    args = parser.parse_args()
    errors = validate()
    if args.base is not None:
        errors.extend(new_skip_errors(args.base))
    if errors:
        print(*errors, sep="\n", file=sys.stderr)
        return 1
    if args.base is not None:
        print(f"no new supported Python skip decorators disabled tests since {args.base}")
    print("contract structure valid; checks were not run and evidence adequacy was not assessed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
