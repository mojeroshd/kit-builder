"""Guard critical prompt files against truncated inline-code spans."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
PROMPTS = (
    ROOT / "START_PROMPT.md",
    ROOT / "FINAL_QA_PROMPT.md",
    ROOT / "AUTOMATIC_SPOKEN_QA.md",
    ROOT / "Deep_Research.md",
    ROOT / "QUERY_ARCHITECT_PROMPT.md",
)


class PromptMarkdownTest(unittest.TestCase):
    def test_inline_backticks_are_balanced_outside_fenced_blocks(self):
        for path in PROMPTS:
            in_fence = False
            fence_char = None
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                match = re.match(r"^\s*(`{3,}|~{3,})", line)
                if match:
                    marker = match.group(1)[0]
                    if not in_fence:
                        in_fence, fence_char = True, marker
                    elif marker == fence_char:
                        in_fence, fence_char = False, None
                    continue
                if in_fence:
                    continue
                inline = re.sub(r"\\`", "", line)
                if len(re.findall(r"`", inline)) % 2:
                    self.fail(f"{path.relative_to(ROOT)}:{number}: unbalanced inline backtick")
            self.assertFalse(in_fence, f"{path.relative_to(ROOT)}: unclosed fenced code block")


if __name__ == "__main__":
    unittest.main()
