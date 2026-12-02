import re
from pathlib import Path
PATTERNS = {
    ".js": re.compile(
        r"""
        ("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)
        |
        (//[^\r\n]*|/\*[\s\S]*?\*/)
        """,
        re.VERBOSE,
    ),
    ".py": re.compile(
        r"""
        ('''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\"|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
        |
        (\#[^\r\n]*)
        """,
        re.VERBOSE,
    ),
    ".css": re.compile(
        r"""
        ("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
        |
        (/\*[\s\S]*?\*/)
        """,
        re.VERBOSE,
    ),
    ".html": re.compile(
        r"""
        ("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
        |
        (<!--[\s\S]*?-->)
        """,
        re.VERBOSE,
    ),
}
SCRIPT_TAG_RE = re.compile(r"(<script\b[^>]*>)([\s\S]*?)(</script>)", re.IGNORECASE)
STYLE_TAG_RE = re.compile(r"(<style\b[^>]*>)([\s\S]*?)(</style>)", re.IGNORECASE)
def strip_comments(code: str, ext: str) -> str:
    return PATTERNS[ext].sub(lambda m: m.group(1) or "", code)
def clean_html_bundle(content: str) -> str:
    content = SCRIPT_TAG_RE.sub(
        lambda m: f"{m.group(1)}{strip_comments(m.group(2), '.js')}{m.group(3)}",
        content,
    )
    content = STYLE_TAG_RE.sub(
        lambda m: f"{m.group(1)}{strip_comments(m.group(2), '.css')}{m.group(3)}",
        content,
    )
    return strip_comments(content, ".html")
def clean_file(input_path: str, output_path: str) -> None:
    src = Path(input_path)
    ext = src.suffix.lower()
    if ext not in PATTERNS:
        raise ValueError(f"Unsupported file type: {ext}. Supported: {', '.join(PATTERNS)}")
    content = src.read_text(encoding="utf-8")
    if ext == ".html":
        no_comments = clean_html_bundle(content)
    else:
        no_comments = strip_comments(content, ext)
    cleaned_lines = [
        line.rstrip() for line in no_comments.splitlines() if line.strip()
    ]
    Path(output_path).write_text("\n".join(cleaned_lines) + "\n", encoding="utf-8")
if __name__ == "__main__":
    file = input("File to cleanse: ")
    clean_file(file, file)