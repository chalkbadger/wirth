from io import BytesIO
import os
from pathlib import Path
import re
import stat
import tokenize
import unicodedata


# The rules enforced here are specified in contracts/claims.md.
ISSUE_URL = re.compile(
    r"https://github\.com/[A-Za-z0-9_-]+/(?!\.{1,2}/)[A-Za-z0-9_.-]+/issues/[1-9][0-9]*"
)
CLAIM_ID = re.compile(r"[a-z0-9][a-z0-9_-]*")
NAME = re.compile(r"[A-Za-z0-9]+([._-][A-Za-z0-9]+)*")
TEST_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
TESTS_LINE = re.compile(r"Tests: \[(.*?)\]\((.*?)\)")
# The greedy result leaves the last code span as the test.
ITEM = re.compile(r"- (.*) `([^`]*)`")
LINKED_ITEM = re.compile(r'- (.*) \[View test\]\(([^\s()]+) "([^"]*)"\)')
# A later issue that adds evidence may link itself in the result's words.
EVIDENCE_ISSUE = re.compile(r"\(\[#[1-9][0-9]*\]\(" + ISSUE_URL.pattern + r"\)\)")
ISSUE_SHAPE = "Issue: https://github.com/<owner>/<repo>/issues/<positive integer>"
TESTS_SHAPE = "Tests: [tests/<claim_id>/](../tests/<claim_id>/)"
ITEM_SHAPE = "- <result> `file::test_name`"
# In a group with its own Tests line, each result ends with its test in an HTML
# comment, which GitHub does not show, and the Tests line links each cited file.
HIDDEN_ITEM = re.compile(r"- (.*) <!-- (.*) -->")
HIDDEN_SHAPE = "- <result> <!-- file::test_name -->"
# A test reference's file has an extension, so a reference has one shape everywhere.
TEST_FILE = r"[^`\s]*\.[A-Za-z0-9]+"
# A code span shaped like a test reference: a file with an extension, then ::name.
VISIBLE_REFERENCE = re.compile(TEST_FILE + r"(?:::[A-Za-z_][A-Za-z0-9_]*)+")
# Counts the references in one item, to find a list with another separator.
SEVERAL_REFERENCES = re.compile(r"\.[A-Za-z0-9]+::\w")
GROUP_TESTS_LINK = r"\[([^\]]*)\]\(([^\s()]*)\)"
GROUP_TESTS_LINE = re.compile(f"Tests: {GROUP_TESTS_LINK}(?:, {GROUP_TESTS_LINK})*")
GROUP_TESTS_SHAPE = "Tests: [<file>](../<tests folder>/<file>)"
CONTENTS_LINE = re.compile(r"- \[.*\]\(#.*\)")
NUMBERED_ENTRY = re.compile(r"(\[[0-9]+\]\(#[^() \t]+\))\.(?: (.*))?")
UNNUMBERED_ENTRY = re.compile(r"- \[(.*)\]\((#[^() \t]+)\)")
NUMBERED_SHAPE = "[number](#claim-anchor). Short label"
UNNUMBERED_SHAPE = "- [Short label](#claim-anchor)"
BULLET = re.compile(r"[ \t]*[-*+][ \t]")
HEADING = re.compile(r"#{1,6}(?:[ \t]+(.*))?")
CLAIM_HEADING = re.compile(r"## \[([^\]]*)\](?: (.*))?")
GROUP_HEADING = re.compile(r"###(?:[ \t]+(.*))?")


def _validate_name(name, kind):
    if NAME.fullmatch(name) is None:
        raise ValueError(f"invalid {kind} {name!r}")


def _resolve_local(root, reference, kind="regular file"):
    current = root
    for component in reference.split("/"):
        # Windows reports a file used as a directory as missing, so check it here.
        if current is not root and not stat.S_ISDIR(mode):
            raise ValueError("path requires a directory component")
        candidate = current / component
        mode = candidate.lstat().st_mode
        # A case-insensitive filesystem resolves wrong spellings; require the exact entry name.
        if component not in os.listdir(current):
            raise ValueError(f"path spelling does not match an existing entry: {component!r}")
        current = candidate
    predicate = {"directory": stat.S_ISDIR, "regular file": stat.S_ISREG}[kind]
    if not predicate(mode):
        raise ValueError(f"must resolve to a {kind}")
    return current


def _path_error(exc):
    if isinstance(exc, FileNotFoundError):
        return "path does not exist"
    return str(exc)


def _validate_path(path):
    for component in path.split("/"):
        _validate_name(component, "evidence-path segment")


def _tests_folder(root, label, link, claim_id):
    if not label.endswith("/"):
        raise ValueError("tests folder path must end with '/'")
    path = label[:-1]
    _validate_path(path)
    if link != "../" + label:
        raise ValueError("link target must be exactly '../' followed by the displayed path")
    _resolve_local(root, path, kind="directory")
    if claim_id is not None and path.split("/")[-1] != claim_id:
        raise ValueError(f"folder {path.split('/')[-1]!r} must be named after the claim ID {claim_id!r}")
    return path


PYTHON_SOURCE_ERRORS = (tokenize.TokenError, SyntaxError, UnicodeError, LookupError)


def _definition_lines(path, content, name):
    if not path.endswith(".py"):
        pattern = re.compile(rb"(?<![A-Za-z0-9_])" + name.encode() + rb"(?![A-Za-z0-9_])")
        for number, line in enumerate(content.splitlines(), 1):
            if pattern.search(line):
                yield number
        return

    source = BytesIO(content.replace(b"\r\n", b"\n").replace(b"\r", b"\n"))
    tokens = tokenize.tokenize(source.readline)
    for token in tokens:
        if token.type != tokenize.NAME or token.string != "def":
            continue
        identifier = next(tokens)
        if identifier.type == tokenize.NAME and identifier.string == name:
            opening = next(tokens)
            if opening.type == tokenize.OP and opening.string in ("(", "["):
                yield token.start[0]


def _reference_error(path, content, name, link):
    found = False
    try:
        for number in _definition_lines(path, content, name):
            found = True
            if link is None or link == f"../{path}#L{number}":
                return None
    except PYTHON_SOURCE_ERRORS:
        if found:
            return f"could not check View test link for {name!r} in {path}: Python could not tokenize the source"
        return f"could not check whether test {name!r} is defined in {path}: Python could not tokenize the source"
    if found:
        return f"View test link must open the line defining {name!r} in {path}"
    return f"test {name!r} is not defined in {path}"


def _group_tests(line, folder):
    """Return the problems of a group's Tests line and the file paths it lists."""
    if GROUP_TESTS_LINE.fullmatch(line) is None:
        return [f"expected '{GROUP_TESTS_SHAPE}', with one link per cited file, separated by ', '"], None
    problems, listed = [], []
    prefix = f"../{folder}/"
    for label, target in re.findall(GROUP_TESTS_LINK, line):
        path = label
        if folder is not None and target != prefix + label:
            # A link into the tests folder lists the file it opens; any other lists its text.
            rest = target[len(prefix):] if target.startswith(prefix) else ""
            try:
                _validate_path(rest)
            except ValueError:
                problems.append(f"link to {label!r} must target '{prefix}{label}'")
            else:
                problems.append(f"link text {label!r} must be the file path within the tests folder, {rest!r}")
                path = rest
        if path in listed:
            problems.append(f"link [{label}]({target}) only once")
        listed.append(path)
    return problems, listed


def _navigation_error(text, plain="must use plain text or inline code, with only the entry number linked"):
    # Inline code can quote Markdown literally. In prose, exclude markup that
    # can create another link, hide a label, or change a task heading's anchor.
    parts = text.split("`")
    if len(parts) % 2 == 0 or any(not span or not span.isprintable() for span in parts[1::2]):
        return "must use paired backticks around printable inline code"
    if any(re.search(r"[\[\]<>*~\\@]|(?<!\w)_|_(?!\w)|#\d|://|www\.|&(?:#\w+|[a-z0-9]+);", part, re.I)
           or (part and not part.isprintable()) for part in parts[::2]):
        return plain
    if not any(part.strip() for part in parts):
        return "must be nonblank"
    return None


def _text_error(text):
    if not text.strip(" \t"):
        return "must be nonblank"
    parts = text.split("`")
    prose_spans = parts[::2]
    code_spans = parts[1::2]
    if len(parts) % 2 == 0 or any(not code for code in code_spans):
        return "must use nonempty, paired single-backtick code spans"
    if any(re.fullmatch(r"[A-Za-z0-9 .,;:'\"()?!-]*", prose) is None for prose in prose_spans) or any(
            re.fullmatch(r"[ -~]+", code) is None for code in code_spans):
        return "must contain only ASCII letters, digits, spaces, allowed punctuation or printable ASCII code spans"
    if re.search(r"[A-Za-z0-9]", text) is None:
        return "must contain at least one ASCII letter or digit"
    for prose in prose_spans:
        if re.search(r"www\.", prose, re.IGNORECASE):
            return "must not contain www. outside code spans"
    return None


# These enclosed letters have Unicode's Alphabetic property despite their Symbol
# category. The slugger keeps them when it reserves a heading anchor.
ENCLOSED_LETTER = re.compile(
    r"[\u24b6-\u24e9\U0001f130-\U0001f149\U0001f150-\U0001f169\U0001f170-\U0001f189]"
)


def _unicode_anchor_character(char):
    category = unicodedata.category(char)
    return (char in " -" or category[0] in "LM" or category in {"Nd", "Nl", "Pc"}
            or ENCLOSED_LETTER.fullmatch(char) is not None)


def _task_name(text):
    # A closing run of hashes in an ATX heading is Markdown, including in "### ###".
    return re.sub(r"(?:^|[ \t]+)#+$", "", text.strip(" \t"))


def _claim_links(lines, *, grouped=False):
    # The list each claim heading needs, linked by the anchor GitHub renders, which
    # counts every heading in the file when it numbers repeats.
    anchors, expected = set(), []
    for line in lines:
        heading = HEADING.fullmatch(line)
        if heading is None:
            continue
        text = (heading.group(1) or "").strip(" \t")
        if grouped and not expected and GROUP_HEADING.fullmatch(line):
            text = _task_name(text)
        # CommonMark trims one space from each end of a code span padded on both sides.
        rendered = re.sub(r"`([^`]*)`", lambda span: span[1][1:-1] if re.fullmatch(r" .*[^ ].* ", span[1])
                          else span[1], text)
        rendered = rendered.lower()
        if grouped and not rendered.isascii():
            # Task names may contain Unicode. GitHub keeps letters, marks, decimal
            # and letter numbers, and connector punctuation in heading anchors.
            base = "".join(c for c in rendered if _unicode_anchor_character(c))
        else:
            base = re.sub(r"[^a-z0-9 _-]", "", rendered)
        base = base.replace(" ", "-")
        anchor, repeat = base, 0
        while anchor in anchors:
            repeat += 1
            anchor = f"{base}-{repeat}"
        anchors.add(anchor)
        if claim := CLAIM_HEADING.fullmatch(line):
            sentence = (claim.group(2) or "").strip(" \t")
            expected.append((sentence, anchor))
    return expected


def _contents_errors(contents, expected):
    # Point at the first line that differs, or at the last line when the list is short.
    for index, (number, line) in enumerate(contents):
        if index >= len(expected) or line != expected[index]:
            break
    else:
        if len(contents) == len(expected):
            return []
    if not expected:
        return [f"{number}: contents list has no claims to list; remove it or add claims"]
    return [f"{number}: contents list does not match the claims; the list should be:\n" + "\n".join(expected)]


def _grouped_contents_errors(contents, claims):
    errors = []
    links = []
    group_at = None
    group_start = 0

    def well_formed(line):
        return UNNUMBERED_ENTRY.fullmatch(line) or NUMBERED_ENTRY.fullmatch(line.removesuffix("\\"))

    # The first well-formed entry sets the form, so a malformed first entry is read
    # in the form the rest of the list uses. With none, the first entry sets it: an
    # entry starting with a Markdown bullet is unnumbered, and any other is numbered.
    entries = [line.rstrip(" \t") for _, line in contents[1:] if not GROUP_HEADING.fullmatch(line)]
    unnumbered = next((UNNUMBERED_ENTRY.fullmatch(line) is not None for line in entries if well_formed(line)), None)
    mixed = False
    for number, line in contents[1:]:
        if group := GROUP_HEADING.fullmatch(line):
            if group_at is not None and len(links) == group_start:
                errors.append(f"{group_at}: group must have at least one entry")
            group_at, group_start = number, len(links)
            if problem := _navigation_error(_task_name(group[1] or "")):
                errors.append(f"{number}: task heading {problem}")
            continue
        if group_at is None:
            errors.append(f"{number}: put this entry under a task heading")
        line = line.rstrip(" \t")
        if unnumbered is None:
            unnumbered = BULLET.match(line) is not None
        link = None
        if (BULLET.match(line) is not None) != unnumbered:
            if not mixed:
                form, shape = ("unnumbered", UNNUMBERED_SHAPE) if unnumbered else ("numbered", NUMBERED_SHAPE)
                errors.append(f"{number}: this contents list is {form}; write each entry as '{shape}'")
            # A malformed entry gets the form message without using it up.
            if well_formed(line):
                mixed = True
        elif unnumbered:
            if (entry := UNNUMBERED_ENTRY.fullmatch(line)) is None:
                errors.append(f"{number}: expected '{UNNUMBERED_SHAPE}'")
            else:
                link = f"- [...]({entry[2]})"
                if problem := _navigation_error(entry[1], "must use plain text or inline code"):
                    errors.append(f"{number}: label {problem}")
        elif (entry := NUMBERED_ENTRY.fullmatch(line.removesuffix("\\"))) is None:
            errors.append(f"{number}: expected '{NUMBERED_SHAPE}'")
        else:
            link = entry[1]
            if problem := _navigation_error(entry[2] or ""):
                errors.append(f"{number}: label {problem}")
        links.append((number, len(links) - group_start + 1, link))

    if group_at is None:
        errors.append(f"{contents[0][0]}: contents must have at least one task group")
    elif len(links) == group_start:
        errors.append(f"{group_at}: group must have at least one entry")

    def expected_link(within_group, anchor):
        return f"- [...](#{anchor})" if unnumbered else f"[{within_group}](#{anchor})"

    # A skipped middle entry shifts the rest of the list. Show the first
    # correction, so the author isn't told to append a claim already present.
    for i, (number, within_group, link) in enumerate(links):
        if i == len(claims):
            errors.append(f"{number}: extra contents entry; remove it or add its claim")
            break
        expected = expected_link(within_group, claims[i][1])
        if link != expected:
            errors.append(f"{number}: expected contents link {expected}")
            break
    else:
        if len(links) < len(claims):
            expected = expected_link(len(links) - group_start + 1, claims[len(links)][1])
            label = "with its label" if unnumbered else "followed by its label"
            errors.append(f"{contents[-1][0] + 1}: add the missing contents entry {expected} here, {label}")
    return errors


def _contract_errors(root, text, label, seen, on_citation):
    # seen maps each claim ID to where it was first used, across all contract files.
    errors = []
    source_lines = text.split("\n")
    numbered_lines = enumerate(source_lines, start=1)
    nonblank_lines = [(number, line) for number, line in numbered_lines if line.strip(" \t")]
    missing_content_line = len(source_lines) if source_lines[-1] == "" else len(source_lines) + 1
    title_at, title = nonblank_lines[0] if nonblank_lines else (missing_content_line, "")
    if not title.startswith("# "):
        errors.append(f"{title_at}: expected '# <nonblank title>'")
    elif problem := _text_error(title[2:]):
        errors.append(f"{title_at}: title {problem}")
    # A missing title must not swallow an Issue line or claim in its place.
    body = nonblank_lines[0 if title.startswith(("Issue:", "## ")) else 1:]
    # An optional contents list sits directly under the title.
    contents = []
    if title.startswith("# ") and body and body[0][1].rstrip(" \t") == "## Contents":
        end = next((i for i, (_, line) in enumerate(body[1:], 1) if line.startswith("## ")), len(body))
        errors.extend(_grouped_contents_errors(body[:end], _claim_links(source_lines, grouped=True)))
        body = body[end:]
    elif title.startswith("# "):
        # Trailing spaces and tabs are invisible on GitHub, so they do not change a line.
        while len(contents) < len(body) and CONTENTS_LINE.fullmatch(body[len(contents)][1].rstrip(" \t")):
            number, line = body[len(contents)]
            contents.append((number, line.rstrip(" \t")))
        body = body[len(contents):]
    if contents:
        expected = [f"- [{sentence}](#{anchor})" for sentence, anchor in _claim_links(source_lines)]
        errors.extend(_contents_errors(contents, expected))
    ids = set()
    claim_at = None
    needs_evidence = False
    # Lines still due directly under the current heading, and whether they are required.
    due, due_required = [], False
    claim_id = None
    folder = None
    # Optional group headings of the current claim, allowed once its Tests line is read.
    groups = {"allowed": False, "names": set(), "at": None, "items": 0, "loose": []}
    # The current group's own Tests line: where it is and the files it lists, with the files
    # its results name ("cited") and those of them that exist ("found").
    # "unread" counts its results not yet read far enough to know their file.
    group_tests = {"due": False, "at": None, "listed": None, "cited": [], "found": [], "unread": 0}

    def finish_group():
        if groups["at"] is not None and not groups["items"]:
            errors.append(f"{groups['at']}: group must have at least one evidence item")
        listed, cited, at = group_tests["listed"], group_tests["cited"], group_tests["at"]
        if listed is not None and folder is not None:
            # A missing file is reported at the result that names it, not here.
            for path in group_tests["found"]:
                if path not in listed:
                    errors.append(f"{at}: add [{path}](../{folder}/{path}) to this Tests line, "
                                  "because a result in this group cites it")
            # A result that can't be read may mean to cite any listed file.
            for path in [] if group_tests["unread"] else dict.fromkeys(listed):
                if path not in cited:
                    errors.append(f"{at}: remove [{path}](../{folder}/{path}) from this Tests line, "
                                  "because no result in this group cites it")
        group_tests.update(due=False, at=None, listed=None, cited=[], found=[], unread=0)

    def finish_claim():
        for name in due if due_required else []:
            shape = ISSUE_SHAPE if name == "Issue" else TESTS_SHAPE
            errors.append(f"{claim_at}: claim must be followed by {shape}")
        if needs_evidence:
            errors.append(f"{claim_at}: claim must have at least one evidence item")
        finish_group()

    for number, line in body:
        if due and due[0] == "Issue":
            due.pop(0)
            if line.startswith("Issue:"):
                if not line.startswith("Issue: ") or ISSUE_URL.fullmatch(line[7:]) is None:
                    errors.append(f"{number}: expected {ISSUE_SHAPE}")
                continue
            if due_required:
                errors.append(f"{claim_at}: claim must be followed by {ISSUE_SHAPE}")
        if due and due[0] == "Tests":
            due.pop(0)
            if line.startswith("Tests:"):
                groups["allowed"] = True
                tests = TESTS_LINE.fullmatch(line)
                if tests is None:
                    errors.append(f"{number}: expected '{TESTS_SHAPE}'")
                    continue
                try:
                    folder = _tests_folder(root, *tests.groups(), claim_id)
                except (OSError, ValueError) as exc:
                    errors.append(f"{number}: tests folder: {_path_error(exc)}")
                continue
            if due_required:
                errors.append(f"{claim_at}: claim must be followed by {TESTS_SHAPE}")
        if group_tests["due"]:
            group_tests["due"] = False
            if line.startswith("Tests:"):
                problems, group_tests["listed"] = _group_tests(line, folder)
                group_tests["at"] = number
                errors.extend(f"{number}: {problem}" for problem in problems)
                continue
        if groups["at"] is not None and line.startswith("Tests:"):
            errors.append(f"{number}: put this Tests line directly under its group heading")
            continue
        if line.startswith("## "):
            finish_claim()
            heading = CLAIM_HEADING.fullmatch(line)
            claim_at, needs_evidence = number, heading is not None
            due, due_required, claim_id, folder = ["Issue", "Tests"], heading is not None, None, None
            groups.update(allowed=False, names=set(), at=None, items=0, loose=[])
            if heading is None:
                errors.append(f"{number}: expected '## [id] <nonblank claim>'")
                continue
            identifier, claim = heading.groups(default="")
            if CLAIM_ID.fullmatch(identifier) is None:
                errors.append(f"{number}: claim ID must start with a lowercase ASCII letter or digit and contain only lowercase letters, digits, '_' or '-'")
            else:
                claim_id = identifier
                if identifier in ids:
                    errors.append(f"{number}: duplicate claim ID {identifier!r}")
                elif identifier in seen:
                    errors.append(f"{number}: duplicate claim ID {identifier!r}, first used at {seen[identifier]}")
                else:
                    seen[identifier] = f"{label}:{number}"
            ids.add(identifier)
            if problem := _text_error(claim):
                errors.append(f"{number}: claim {problem}")
        elif groups["allowed"] and (group := GROUP_HEADING.fullmatch(line)):
            finish_group()
            # Results above the first group are reported here, all before this line.
            for loose in [] if groups["names"] else groups["loose"]:
                errors.append(f"{loose}: put this result under a group heading, because its claim has groups")
            name = (group[1] or "").strip(" \t")
            if problem := _text_error(name):
                errors.append(f"{number}: group name {problem}")
            # Runs of spaces outside code spans render as one, so they name the same group.
            key = "`".join(re.sub(r"[ \t]+", " ", part) if index % 2 == 0 else part
                           for index, part in enumerate(name.split("`")))
            if not problem and key in groups["names"]:
                errors.append(f"{number}: duplicate group name {name!r} in this claim")
            groups["names"].add(key)
            groups.update(at=number, items=0)
            group_tests["due"] = True
        elif line.startswith("- "):
            needs_evidence = False
            if groups["at"] is None:
                groups["loose"].append(number)
            groups["items"] += 1
            if claim_at is None:
                errors.append(f"{number}: evidence must follow a claim heading")
            link = None
            hidden = HIDDEN_ITEM.fullmatch(line)
            if group_tests["at"] is not None:
                group_tests["unread"] += 1
                shape = "<!-- file::test_name -->"
                visible = ITEM.fullmatch(line) or LINKED_ITEM.fullmatch(line)
                if hidden is not None:
                    # A visible reference left before the hidden one, as when converting a line.
                    # Other inline code may end a result.
                    before = ITEM.fullmatch("- " + hidden[1])
                    if (before is not None and (before[2] == hidden[2] or VISIBLE_REFERENCE.fullmatch(before[2]))
                            or LINKED_ITEM.fullmatch("- " + hidden[1])):
                        visible = True
                if visible:
                    errors.append(f"{number}: this group has a Tests line, so write the test as {shape} "
                                  "in place of the visible reference")
                    continue
                if hidden is None:
                    errors.append(f"{number}: expected '{HIDDEN_SHAPE}', because this group has a Tests line")
                    continue
                result, test = hidden.groups()
            elif hidden is not None:
                errors.append(f"{number}: write the test as `file::test_name`; a hidden reference needs "
                              "a group heading with a Tests line under it")
                continue
            elif item := ITEM.fullmatch(line):
                result, test = item.groups()
                shape = "`file::test_name`"
            elif item := LINKED_ITEM.fullmatch(line):
                result, link, test = item.groups()
                shape = "`file::test_name`"
            else:
                errors.append(f"{number}: expected '{ITEM_SHAPE}', ending with the test in a code span")
                continue
            # Remove issue links from the prose only; a code span keeps them literally.
            parts = result.split("`")
            parts[::2] = [EVIDENCE_ISSUE.sub("", prose) for prose in parts[::2]]
            if result.strip(" \t") and not "`".join(parts).strip(" \t"):
                errors.append(f"{number}: evidence result needs words besides the issue link")
            elif problem := _text_error("`".join(parts)):
                errors.append(f"{number}: evidence result {problem}")
            # A hidden reference can name several tests that show the same result.
            tests = test.split(", ") if group_tests["at"] is not None else [test]
            if group_tests["at"] is not None:
                if (any(len(SEVERAL_REFERENCES.findall(item)) > 1 for item in tests)
                        or len(tests) > 1 and any(item != item.strip() for item in tests)):
                    errors.append(f"{number}: separate the tests in {test!r} with ', '")
                    continue
                group_tests["unread"] += len(tests) - 1
            if len(set(tests)) != len(tests):
                errors.append(f"{number}: cite each test once in a result")
            for test in tests:
                path, separator, name = test.rpartition("::")
                if "::" in path:
                    errors.append(f"{number}: test {test!r} includes a class; write {shape} without it")
                    continue
                if not separator:
                    errors.append(f"{number}: test {test!r} must be written {shape}, with the file relative to the claim's tests folder")
                    continue
                if TEST_NAME.fullmatch(name) is None:
                    errors.append(f"{number}: test name {name!r} must match `[A-Za-z_][A-Za-z0-9_]*`")
                try:
                    _validate_path(path)
                    if group_tests["at"] is not None:
                        group_tests["unread"] -= 1
                        if path not in group_tests["cited"]:
                            group_tests["cited"].append(path)
                    if folder is None:
                        continue
                    found = _resolve_local(root, f"{folder}/{path}")
                    # Checked once the file resolves, so a missing file or a folder gets its own error.
                    if re.fullmatch(TEST_FILE, path) is None:
                        shape_ext = shape.replace("file::", "file.ext::")
                        errors.append(f"{number}: test file {path!r} has no extension; write {shape_ext}")
                        continue
                except (OSError, ValueError) as exc:
                    errors.append(f"{number}: evidence reference: {_path_error(exc)}")
                    continue
                if group_tests["at"] is not None and path not in group_tests["found"]:
                    group_tests["found"].append(path)
                try:
                    content = found.read_bytes()
                except OSError as exc:
                    errors.append(f"{number}: evidence reference: cannot read: {exc.strerror or exc}")
                    continue
                if TEST_NAME.fullmatch(name):
                    if problem := _reference_error(f"{folder}/{path}", content, name, link):
                        errors.append(f"{number}: {problem}")
                    elif on_citation is not None:
                        on_citation(f"{folder}/{path}", name, f"{label}:{number}", content)
        else:
            # A result written without the space after its bullet may mean to cite any listed file.
            if group_tests["at"] is not None and line.startswith(("-", "*", "+")):
                group_tests["unread"] += 1
            errors.append(f"{number}: unexpected content; expected a claim heading or evidence item")
    finish_claim()
    if claim_at is None:
        errors.append(f"{missing_content_line}: contract must have at least one claim")
    return errors


def validate(on_citation=None):
    """Return contract errors, optionally visiting each valid citation."""
    contracts = []
    try:
        root = Path.cwd().resolve()
        if os.path.exists(root / "contracts"):
            directory = _resolve_local(root, "contracts", kind="directory")
            contracts = sorted(directory.iterdir(), key=lambda path: path.name)
    except (OSError, ValueError) as exc:
        return [f"cannot discover contracts/: {_path_error(exc)}"]
    if not contracts:
        return ["no contracts found in contracts/"]
    errors = []
    seen = {}
    for entry in contracts:
        label = f"contracts/{entry.name}"
        if not entry.name.endswith(".md"):
            errors.append(f"{label}: unexpected entry; expected a direct *.md regular file")
            continue
        # No continue: a bad filename must not hide the contract's other errors.
        try:
            _validate_name(entry.name, "contract filename")
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
        try:
            path = _resolve_local(root, label)
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: {_path_error(exc)}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: cannot read Markdown: {exc}")
            continue
        errors.extend(f"{label}:{error}" for error in _contract_errors(root, text, label, seen, on_citation))
    return errors
