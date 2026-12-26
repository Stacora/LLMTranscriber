import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from LLMFeatures.LLMFeatures import (
    SUMMARY_SYSTEM_PROMPT,
    SUMMARY_USER_PROMPT_TEMPLATE,
    organize_transcript,
)


class SummaryTests(unittest.TestCase):
    def test_organize_transcript_uses_original_prompt_and_model(self):
        client = Mock()
        client.responses.create.return_value = SimpleNamespace(
            output_text="  # Resumen\n- punto  "
        )

        result = organize_transcript("texto de la reunion", client)

        self.assertEqual(result, "# Resumen\n- punto")
        client.responses.create.assert_called_once()
        kwargs = client.responses.create.call_args.kwargs
        self.assertEqual(kwargs["model"], "gpt-4o-mini")
        self.assertEqual(kwargs["input"][0]["role"], "system")
        self.assertEqual(kwargs["input"][0]["content"], SUMMARY_SYSTEM_PROMPT)
        self.assertEqual(kwargs["input"][1]["role"], "user")
        self.assertEqual(
            kwargs["input"][1]["content"],
            SUMMARY_USER_PROMPT_TEMPLATE.format(raw_transcript="texto de la reunion"),
        )


if __name__ == "__main__":
    unittest.main()
