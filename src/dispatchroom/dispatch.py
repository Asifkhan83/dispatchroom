from dispatchroom.errors import StopError


class Dispatch:
    def __init__(self, text: str) -> None:
        self.text = text
        self.lines = text.split("\n")
        self.subject = read_label(self.lines, 0, "subject:")
        self.preview = read_label(self.lines, 1, "preview:")
        self.body = "\n".join(self.lines[2:])
        self.links = find_links(text)

    def personalize(self, first_name: str) -> "Dispatch":
        return Dispatch(self.text.replace("{{first_name}}", first_name))


def read_label(lines: list[str], index: int, label: str) -> str:
    if len(lines) <= index:
        return ""
    line = lines[index].strip()
    if line.lower().split(label)[0] != "":
        return ""
    return line[len(label):].strip()


def find_links(text: str) -> list[str]:
    links = []
    parts = text.split("](")
    for part in parts[1:]:
        if part.startswith("http"):
            links = links + [part.split(")")[0]]
    return links


def read_dispatch(path: str) -> Dispatch:
    try:
        file = open(path, encoding="utf-8")
    except FileNotFoundError:
        raise StopError("There is no file at " + path + ".")
    return Dispatch(file.read())
