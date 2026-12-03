"""Make the original English video and its Spanish dub from timed narration."""
import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent
RATE = 24000
DURATION = 31
CUES = [
    (0.6, "Atlas has a room of twenty-three people. How likely is a shared birthday?",
     "Atlas tiene una sala con veintitrés personas. ¿Qué probabilidad hay de que dos compartan cumpleaños?"),
    (8.2, "Assume birthdays are independent and equally likely across three hundred sixty-five days.",
     "Supongamos que los cumpleaños son independientes y que los trescientos sesenta y cinco días son igual de probables."),
    (16.0, "First find the chance that every birthday is different. Each new person has one fewer day available.",
     "Primero calculamos la probabilidad de que todos sean distintos. Para cada persona nueva queda un día menos."),
    (24.0, "Subtract that chance from one. A shared birthday is just over fifty percent likely.",
     "Calculamos uno menos ese valor. La probabilidad de compartir cumpleaños supera por poco el cincuenta por ciento.")
]


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def probability(n):
    return 1 - math.prod((365-i)/365 for i in range(n))


def chart(path, language):
    im = Image.new('RGB', (960, 540), '#f6f1e7')
    draw = ImageDraw.Draw(im)
    bold = '/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf'
    regular = '/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf'
    def label(x, y, val, size, color='#21352e', face=regular):
        draw.text((x,y), val, font=ImageFont.truetype(face,size), fill=color)
    es = language == 'es'
    label(52,32,'ATLAS  /  PROBABILIDAD' if es else 'ATLAS  /  PROBABILITY',18,'#387563',bold)
    label(50,66,'¿Un cumpleaños compartido?' if es else 'A birthday in common?',43,face=bold)
    label(53,140,'Probabilidad de al menos una coincidencia' if es else 'Chance of at least one shared birthday',20)
    def coord(n, p): return (int(88+(n-1)*16.4), int(405-p*197))
    for p in (0,.5,1):
        y = coord(1,p)[1]
        draw.line((85,y,902,y),fill='#c5ccc3',width=2)
        label(31,y-13,f'{int(100*p)}%',15)
    xs=[coord(n,probability(n)) for n in range(1,51)]
    draw.line(xs,fill='#15785f',width=5)
    for n in (1,10,20,30,40,50):
        x,y=coord(n,0)
        label(x-7,y+7,str(n),16)
    label(758,439,'Personas en la sala' if es else 'People in the room',16)
    x,y=xs[22]
    draw.ellipse((x-8,y-8,x+8,y+8),fill='#b14628')
    label(x-104,y-45,'23  (50,73 %)' if es else '23  (50.73%)',22,'#963b22',bold)
    im.save(path)


def soundtrack():
    t = np.arange(DURATION*RATE)/RATE
    bed = .018*np.sin(2*math.pi*165*t) + .009*np.sin(2*math.pi*247.5*t)
    for start,_,_ in CUES:
        dt=t-(start-.45)
        mask=(dt>=0)&(dt<.24)
        bed[mask]+=.09*np.exp(-15*dt[mask])*np.sin(2*math.pi*880*dt[mask])
    return bed


def stamp(s):
    n=round(s*1000)
    return f'00:00:{n//1000:02},{n%1000:03}'


def output(language, args, tmp, bed):
    mix=bed.copy()
    subtitles, timing = [], []
    for i,(start,en,es) in enumerate(CUES):
        line=es if language=='es' else en
        raw=tmp/f'{language}-{i}.wav'
        if language=='es':
            run(args.piper,'-m',args.model,'-f',str(raw),input=line.encode('utf-8'),
                stdout=subprocess.DEVNULL)
        else:
            src=tmp/f'en-{i}.txt'
            src.write_text(en)
            run('ffmpeg','-v','error','-y','-f','lavfi','-i',
                f'flite=textfile={src}:voice=slt',str(raw))
        rate, samples=wavfile.read(raw)
        voice=samples.astype(float)/32768
        div=math.gcd(rate,RATE)
        voice=resample_poly(voice, RATE//div,rate//div)
        audible=np.flatnonzero(np.abs(voice)>.005)
        if not audible.size: raise ValueError(f'Silent line {i}')
        voice=voice[max(0,audible[0]-240):audible[-1]+241]
        end=start+len(voice)/RATE
        limit=CUES[i+1][0] if i+1<len(CUES) else DURATION
        if end>limit-.15: raise ValueError(f'{language} line {i+1} ends at {end}, slot ends at {limit}')
        start_sample=round(start*RATE)
        mix[start_sample:start_sample+len(voice)] += voice*.73/max(abs(voice))
        subtitles.append(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n{line}\n')
        timing.append({'start_s':start,'end_s':round(end,3),'line':line})
    if np.max(np.abs(mix))>=1: raise ValueError('Mix clipped')
    srt=ROOT/f'{language}.srt'
    srt.write_text('\n'.join(subtitles),encoding='utf-8')
    audio=tmp/f'{language}.wav'
    wavfile.write(audio,RATE,(mix*32767).astype(np.int16))
    slide=tmp/f'{language}.png'
    chart(slide,language)
    run('ffmpeg','-v','error','-y','-loop','1','-framerate','24','-i',str(slide),
        '-i',str(audio),'-i',str(srt),'-map','0:v','-map','1:a','-map','2:s',
        '-c:v','libx264','-tune','stillimage','-pix_fmt','yuv420p','-c:a','aac',
        '-b:a','96k','-c:s','mov_text','-metadata:s:s:0','language='+('spa' if language=='es' else 'eng'),
        '-movflags','+faststart','-t',str(DURATION),str(ROOT/f'{language}.mp4'))
    return timing


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--piper',default='piper')
    ap.add_argument('--model',required=True)
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as workdir:
        bed=soundtrack()
        timings={lang:output(lang,args,Path(workdir),bed) for lang in ('en','es')}
    (ROOT/'timings.json').write_text(json.dumps(timings,indent=2,ensure_ascii=False)+'\n')
