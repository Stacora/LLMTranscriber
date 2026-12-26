from pathlib import Path
import sys
import os

# sys.path.append(os.path.abspath(".."))

import utils.AudioTools.audio_tools as ats
from core import config
from utils.LLMFeatures import LLMFeatures as llmf

class ProcessFile:
    def __init__(self, file):
        self.file = file
        self.in_path = Path('../Audios/')
        self.out_path = Path('../Audios/converted')
        
        self.filename_str = 'mp3audio'
        self.mp3audio_filename = self.convertMP3()
        self.mp3AudioPartsPath = self.splitMP3Audios()
        self.allTranscription, self.dicTranscription = self.LLMtranscript()
        self.txt_filename = self.filename_str + "_Transcription.txt"
    
    def convertMP3(self)->str:
        ats.convert_to_mp3_flexStr(input_audio = self.file,
                                   out_dir = self.out_path,
                                   filename = self.filename_str)
        
        file_name_str = str(self.filename_str) + ".mp3"
        return str(self.out_path) + "/" + file_name_str
        
    def splitMP3Audios(self)->list():
        return ats.split_audio_with_overlap(
            input_path = self.mp3audio_filename,
            chunk_ms=20 * 60 * 1000,
            overlap_ms=2000
        )
    
    def LLMtranscript(self):
        allTranscription, dicTranscription = llmf.transcript_all(self.mp3AudioPartsPath, model = config.openai_client)
        # file_name = self.filename_str + "_Transcription.txt"
        
        return allTranscription, dicTranscription