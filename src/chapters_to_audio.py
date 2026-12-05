from kokoro import KPipeline
from IPython.display import display, Audio
import soundfile as sf
import torch
import os
import numpy as np

SR = 24000
pipeline_en = KPipeline(lang_code='a')
pipeline_fr = KPipeline(lang_code='f')

pronunciations_en = []
pronunciations_fr = []
with open("src/pronunciations", 'r') as file:
        pronunciations_en = [l.strip().split(":") for l in file if len(l) > 1]


def speak(pipeline, text, voice):
    chunks = [audio.numpy() for _, _, audio in pipeline(text, voice=voice)]
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)

def silence(seconds):
    return np.zeros(int(seconds * SR), dtype=np.float32)

def process_line(line, lang):
    if(line[0] in "1234567890"):
        cut = line.index(".")
        line = line[cut+1:].strip()
    
    if(lang == 'en'):
        pronunciations = pronunciations_en if lang =='en' else pronunciations_fr
        i = 0
        while i < len(line)-1:
            for pronunciation in pronunciations:
                end = i+len(pronunciation[0])
                if(end > len(line)): continue

                matcher = line[i:end]
                if matcher == pronunciation[0]:
                    line = line[:i]+"["+line[i:end]+"]("+pronunciation[1]+")"+line[end:]

                    i+= len(pronunciation[0])+len(pronunciation[1])+3
            
            i+=1
    
    return line.strip()

def flatten(arr):
    target = []
    for c in arr:
        if isinstance(c, list):
            target.extend(c)
        else:
            target.append(c)
    
    return target

chapter_text_dir_en = "src/chapters_en/"
chapter_text_dir_fr = "src/chapters_fr/"
chapter_audio_dir_en = "src/audio/en/"
chapter_audio_dir_fr = "src/audio/fr/"
chapter_audio_dir_mixed = "src/audio/mixed/"

chapter_filenames = os.listdir(chapter_text_dir_en)

for filename in chapter_filenames:
    print("Starting "+filename+"...")
    lines_en = []
    if not (os.path.exists(chapter_text_dir_en+filename) and os.path.exists(chapter_text_dir_fr+filename)):
        continue

    with open(chapter_text_dir_en+filename, 'r') as file:
        lines_en = [process_line(l, 'en') for l in file if len(l) > 1]

    
    with open(chapter_text_dir_fr+filename, 'r') as file:
        lines_fr = [process_line(l, 'fr') for l in file if len(l) > 1]
    

    length = min(len(lines_en), len(lines_fr))

    for i in range(length):
        sentences_en = lines_en[i].split('.')
        sentences_fr = lines_fr[i].split('.')

        if len(sentences_en) != len(sentences_fr):
            print("INTERLEAVE: FAILED")
            continue
        
        print("INTERLEAVE: SUCCESS")
        for j in range(len(sentences_en)):
            if len(sentences_en[j]) == 0 : continue
            sentences_en[j] = sentences_en[j].strip()+"."
            sentences_fr[j] = sentences_fr[j].strip()+"."

        lines_en[i] = sentences_en
        lines_fr[i] = sentences_fr
    
    lines_en = flatten(lines_en)
    lines_fr = flatten(lines_fr)

    # print(lines_en)
    # print(lines_fr)
    # continue

    parts_en = []
    parts_fr = []
    parts_mixed = []
    for i in range(length):
        speech_en = speak(pipeline_en, lines_en[i], 'af_heart')
        print(f"\r{filename} English TTS {i}\t French TTS {i-1}   ", end="", flush=True)
        speech_fr = speak(pipeline_fr, lines_fr[i], 'ff_siwis')
        print(f"\r{filename} English TTS {i}\t French TTS {i}   ", end="", flush=True)

        parts_en.append(speech_en)
        parts_fr.append(speech_fr)

        parts_mixed.append(speech_fr)
        parts_mixed.append(speech_en)
    

    sf.write(chapter_audio_dir_en+filename+'.wav', np.concatenate(parts_en), SR)
    sf.write(chapter_audio_dir_fr+filename+'.wav', np.concatenate(parts_fr), SR)
    sf.write(chapter_audio_dir_mixed+filename+'.wav', np.concatenate(parts_mixed), SR)
    print()
    print(filename+".wav saved!")