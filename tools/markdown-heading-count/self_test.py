import unittest

from markdown_heading_count import count_headings, heading_lines

SAMPLE = "\n".join([
    "# Title",
    "## Section",
    "text",
    "#hashtag",
    "####### seven",
    "```",
    "# Inside fence",
    "```",
    "~~~",
    "### Inside tilde",
    "~~~",
    "    # Indented code",
    "###### Deep",
    "## Second",
    "````",
    "```",
    "# Still inside",
    "````",
    "### After",
])


class HeadingCountTest(unittest.TestCase):
    def test_sample_counts(self):
        result = count_headings(SAMPLE)
        self.assertEqual(result["total"], 5)
        self.assertEqual(result["levels"], {1: 1, 2: 2, 3: 1, 4: 0, 5: 0, 6: 1})

    def test_sample_per_line(self):
        self.assertEqual(heading_lines(SAMPLE), [
            (1, 1, "Title"),
            (2, 2, "Section"),
            (13, 6, "Deep"),
            (14, 2, "Second"),
            (19, 3, "After"),
        ])

    def test_empty_text(self):
        result = count_headings("")
        self.assertEqual(result, {"total": 0, "levels": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}})
        self.assertEqual(heading_lines(""), [])

    def test_unclosed_fence_to_eof(self):
        text = "# Before\n```\n# Hidden\n## Also hidden"
        self.assertEqual(count_headings(text)["total"], 1)
        self.assertEqual(heading_lines(text), [(1, 1, "Before")])

    def test_closing_hashes_and_empty_heading(self):
        text = "## Title ##\n#"
        self.assertEqual(heading_lines(text), [(1, 2, "Title"), (2, 1, "")])


if __name__ == "__main__":
    unittest.main()
