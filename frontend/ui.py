from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import AudioTools.audio_tools as ats
import LLMFeatures.LLMFeatures as llmf
