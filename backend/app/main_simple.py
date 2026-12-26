from pathlib import Path
import utils.AudioTools.audio_tools as ats
from core import config
from utils.LLMFeatures import LLMFeatures as llmf

file_name = input("Write the name of your file with extension:")

## Defining where to import the files from
audio_filename = Path(f"../Audios/{file_name}")
in_path = Path('../Audios/')
out_path = Path('../Audios/converted')

## Converting it to mp3 files
ats.convert_to_mp3(input_path=audio_filename, out_dir=out_path)

file_name_str = str(audio_filename.stem) + '.mp3'
mp3audio_filename = str(audio_filename.with_name("converted")) + '/' + file_name_str

mp3AudioPartsPath = ats.split_audio_with_overlap(
    input_path=mp3audio_filename,
    chunk_ms=20 * 60 * 1000,
    overlap_ms=2000
)

allTranscription, dicTranscription = llmf.transcript_all(mp3AudioPartsPath, model = config.openai_client)

file_name = audio_filename.stem + "_Transcription.txt"


## folder path
folder_transcription = Path('../Transcriptions')

if not (folder_transcription.exists() and folder_transcription.is_dir()):
    folder_transcription.mkdir(parents=True, exist_ok=True)
    

with open(f'../Transcriptions/{file_name}', "w", encoding = "utf-8") as f:
    f.write(allTranscription)