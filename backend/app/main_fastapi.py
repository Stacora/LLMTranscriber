## FastAPI
from typing import Annotated
from fastapi import FastAPI, File, UploadFile
import io

## Dev
# from pathlib import Path
# import utils.AudioTools.audio_tools as ats
# from core import config
# from utils.LLMFeatures import LLMFeatures as llmf
from utils.classProcess import ProcessFile

app = FastAPI()

@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    # contents = await file.read()
    contents = file
    audio_io = io.BytesIO(contents)
    
    transcriptionProcess = ProcessFile(file = audio_io)
    # transcriptions = transcriptionProcess.allTranscription
    dict_transcriptions = transcriptionProcess.dicTranscription
    
    return {dict_transcriptions}