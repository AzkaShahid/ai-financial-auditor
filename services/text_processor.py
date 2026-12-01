import re
import unicodedata


def normalize_text(text):

    if not text:
        return ""

    text = unicodedata.normalize("NFC", text)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = text.replace("\u00a0", " ")
    text = text.replace("\x00", "")

    lines = []

    for line in text.split("\n"):

        line = re.sub(r"[ \t]+", " ", line)

        line = line.strip()

        lines.append(line)

    text = "\n".join(lines)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()