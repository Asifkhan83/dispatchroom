from dispatchroom.dispatch import Dispatch


def check_subject(dispatch: Dispatch) -> list[str]:
    first_line = dispatch.lines[0].strip()
    parts = first_line.lower().split("subject:")
    if len(parts) < 2 or parts[0] != "":
        return ["missing"]
    subject = parts[1].strip()
    if subject == "":
        return ["empty"]
    if len(subject) > 50:
        return ["too long"]
    return []


def check_preview(dispatch: Dispatch) -> list[str]:
    if len(dispatch.lines) < 2:
        return ["preview missing"]
    parts = dispatch.lines[1].strip().lower().split("preview:")
    if len(parts) < 2 or parts[0] != "":
        return ["preview missing"]
    if len(parts[1].strip()) > 90:
        return ["line 2: preview too long"]
    return []


def check_greeting(dispatch: Dispatch) -> list[str]:
    if "{{first_name}}" not in dispatch.text:
        return ["no {{first_name}} greeting"]
    return []


def check_link(dispatch: Dispatch) -> list[str]:
    links = 0
    line_number = 0
    for line in dispatch.lines:
        line_number = line_number + 1
        links = links + len(line.split("](http")) - 1
        if links > 1:
            return ["line " + str(line_number) + ": more than one link"]
    if links == 0:
        return ["no link"]
    return []


def check_footer(dispatch: Dispatch) -> list[str]:
    if "\nYou're getting this because" not in dispatch.text:
        return ["footer missing"]
    if "Opt out: {{opt_out_url}}" not in dispatch.text:
        return ["footer missing"]
    filled = []
    footer_line = 0
    line_number = 0
    for line in dispatch.lines:
        line_number = line_number + 1
        if line.strip() != "":
            filled = filled + [line.strip()]
        parts = line.strip().split("You're getting this because")
        if footer_line == 0 and len(parts) > 1 and parts[0] == "":
            footer_line = line_number
    not_at_end = ["line " + str(footer_line) + ": footer not at the end"]
    if len(filled) < 2:
        return not_at_end
    second_last = filled[len(filled) - 2]
    last = filled[len(filled) - 1]
    if second_last.split("You're getting this because")[0] != "":
        return not_at_end
    if "Opt out: {{opt_out_url}}" not in last:
        return not_at_end
    return []


def check_dispatch(dispatch: Dispatch) -> list[str]:
    problems = []
    for problem in check_subject(dispatch):
        if problem == "missing":
            problems = problems + [problem]
        else:
            problems = problems + ["line 1: " + problem]
    problems = problems + check_preview(dispatch)
    problems = problems + check_greeting(dispatch)
    problems = problems + check_link(dispatch)
    problems = problems + check_footer(dispatch)
    return problems
