import ast
import importlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_APP = ROOT / "backend" / "app"


class ImportAndEntrypointTests(unittest.TestCase):
    def test_canonical_imports(self):
        audio_tools = importlib.import_module("AudioTools.audio_tools")
        llm_features = importlib.import_module("LLMFeatures.LLMFeatures")
        pipeline = importlib.import_module("backend.services.pipeline")
        config = importlib.import_module("backend.core.config")

        self.assertTrue(hasattr(audio_tools, "convert_to_mp3"))
        self.assertTrue(hasattr(llm_features, "transcript_all"))
        self.assertTrue(hasattr(llm_features, "organize_transcript"))
        self.assertTrue(hasattr(pipeline, "process_audio"))
        self.assertIsNone(config._OPENAI_CLIENT)

    def test_backend_adapters_reuse_canonical_functions(self):
        sys.path.insert(0, str(BACKEND_APP))
        try:
            backend_audio = importlib.import_module("utils.AudioTools.audio_tools")
            backend_llm = importlib.import_module("utils.LLMFeatures.LLMFeatures")
            canonical_audio = importlib.import_module("AudioTools.audio_tools")
            canonical_llm = importlib.import_module("LLMFeatures.LLMFeatures")

            self.assertIs(backend_audio.convert_to_mp3, canonical_audio.convert_to_mp3)
            self.assertIs(backend_llm.transcript_all, canonical_llm.transcript_all)
            self.assertIs(backend_llm.organize_transcript, canonical_llm.organize_transcript)
        finally:
            if str(BACKEND_APP) in sys.path:
                sys.path.remove(str(BACKEND_APP))

    def test_backend_config_import_does_not_create_client(self):
        sys.path.insert(0, str(BACKEND_APP))
        try:
            if "core.config" in sys.modules:
                del sys.modules["core.config"]
            config = importlib.import_module("core.config")
            self.assertEqual(config.AUDIO_MODEL, "whisper-1")
            self.assertFalse(hasattr(config, "_OPENAI_CLIENT") and config._OPENAI_CLIENT)
        finally:
            if str(BACKEND_APP) in sys.path:
                sys.path.remove(str(BACKEND_APP))

    def test_python_entrypoints_parse(self):
        files = [
            ROOT / "app.py",
            ROOT / "frontend" / "ui.py",
            ROOT / "transcribe_openai.py",
            ROOT / "backend" / "app" / "main_fastapi.py",
            ROOT / "backend" / "app" / "main_simple.py",
            ROOT / "backend" / "app" / "utils" / "classProcess.py",
            ROOT / "backend" / "services" / "pipeline.py",
        ]
        for path in files:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_notebook_import_style_still_resolves(self):
        notebook_dir = ROOT / "Notebooks"
        sys.path.insert(0, str(ROOT))
        try:
            audio_tools = importlib.import_module("AudioTools.audio_tools")
            llm_features = importlib.import_module("LLMFeatures.LLMFeatures")
            self.assertTrue(callable(audio_tools.convert_to_mp3))
            self.assertTrue(callable(llm_features.transcript_all))
            self.assertTrue((notebook_dir / "02_CleanTranslatorAlgorithm.ipynb").exists())
        finally:
            if str(ROOT) in sys.path:
                sys.path.remove(str(ROOT))


if __name__ == "__main__":
    unittest.main()
