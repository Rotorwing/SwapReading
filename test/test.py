from kokoro import KPipeline
from IPython.display import display, Audio
import soundfile as sf
import torch

pipeline = KPipeline(lang_code='a')
text = '''
[Kokoro](/kˈOkəɹO/) is an open-weight TTS model with 82 million parameters. Despite its lightweight architecture, it delivers comparable quality to larger models while being significantly faster and more cost-efficient. With Apache-licensed weights, [Kokoro](/kˈOkəɹO/) can be deployed anywhere from production environments to personal projects.
'''
text='''[Lehi](/ˈliːhaɪ/) takes his family into the wilderness by the Red Sea—They leave their property—Lehi offers a sacrifice to the Lord'''
generator = pipeline(text, voice='af_heart') #af_heart ff_siwis
for i, (gs, ps, audio) in enumerate(generator):
    print(i, gs, ps)
    # display(Audio(data=audio, rate=24000, autoplay=i==0))
    sf.write(f'test/output/{i}.wav', audio, 24000)