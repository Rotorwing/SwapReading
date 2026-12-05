from kokoro import KPipeline
from IPython.display import display, Audio
import soundfile as sf
import torch
import os
import numpy as np
from chapters_to_chunks import Chunk
import subprocess

SR = 24000
pipeline_en = KPipeline(lang_code='a')
pipeline_fr = KPipeline(lang_code='f')

def speak(pipeline, text, voice):
    chunks = [audio.numpy() for _, _, audio in pipeline(text, voice=voice)]
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)

def process_line(line):
    return Chunk.from_data_string(line)

def compress_file(filepath):
    subprocess.Popen(["src/compress-file.sh", filepath], stdout=subprocess.DEVNULL)

chapter_text_dir = "src/chapters_chunked/"
chapter_audio_dir = "src/audio/chunks/"


chapter_filenames = os.listdir(chapter_text_dir)
for filename in chapter_filenames:
    print("Starting "+filename+"...")

    with open(chapter_text_dir+filename, 'r') as file:
        chunks = [process_line(l) for l in file if len(l) > 1]
    
    for i in range(len(chunks)):
        chunk = chunks[i]
        speech_en = speak(pipeline_en, chunk.text_en, 'af_heart')
        print(f"\r{filename} English TTS {i}\t French TTS {i-1}   ", end="", flush=True)
        speech_fr = speak(pipeline_fr, chunk.text_fr, 'ff_siwis')
        print(f"\r{filename} English TTS {i}\t French TTS {i}   ", end="", flush=True)

        base_audio_filename = "{}_{}_{}".format(chunk.chapter, chunk.verse, chunk.chunk_num)

        audio_filename_en = chapter_audio_dir+base_audio_filename+"_en.wav"
        audio_filename_fr = chapter_audio_dir+base_audio_filename+"_fr.wav"

        sf.write(audio_filename_en, speech_en, SR)
        sf.write(audio_filename_fr, speech_fr, SR)

        compress_file(audio_filename_en)
        compress_file(audio_filename_fr)