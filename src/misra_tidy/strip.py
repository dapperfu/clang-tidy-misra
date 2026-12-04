"""Drop comments and literals so detectors see code tokens."""


def strip_code(src: str) -> str:
    out: list[str] = []
    index = 0
    length = len(src)
    while index < length:
        if src.startswith("//", index):
            newline = src.find("\n", index)
            if newline < 0:
                break
            out.append("\n")
            index = newline + 1
            continue
        if src.startswith("/*", index):
            end = src.find("*/", index + 2)
            if end < 0:
                break
            out.append(" ")
            index = end + 2
            continue
        out.append(src[index])
        index += 1
    return "".join(out)
