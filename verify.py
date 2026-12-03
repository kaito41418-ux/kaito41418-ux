"""Check the actual decoded media and subtitle packets, independently of the build."""
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np

ROOT = Path(__file__).parent
RATE = 24000


def command(*argv):
    return subprocess.check_output(argv)


def time(s):
    h, m, sec, ms = map(int, re.split('[:,]', s))
    return h*3600 + m*60 + sec + ms/1000


def entries(text):
    result=[]
    for chunk in text.strip().replace('\r','').split('\n\n'):
        idx,span,line=chunk.split('\n',2)
        first,last=span.split(' --> ')
        result.append((int(idx),time(first),time(last),line.strip()))
    return result


records={}
for lang, tag in [('en','eng'),('es','spa')]:
    path = str(ROOT/f'{lang}.mp4')
    streams=json.loads(command('ffprobe','-v','error','-show_streams','-of','json',path))['streams']
    video,audio,sub=streams
    assert (video['width'],video['height'],int(video['nb_frames']))==(960,540,744)
    assert audio['codec_name']=='aac' and sub['tags']['language']==tag
    command('ffmpeg','-v','error','-xerror','-i',path,'-map','0:v','-f','null','-')
    decoded=entries(command('ffmpeg','-v','error','-i',path,'-map','0:s:0','-f','srt','-').decode())
    assert decoded==entries((ROOT/f'{lang}.srt').read_text())
    assert len(decoded)==4 and 'Atlas' in decoded[0][3]
    assert all(x[2]<y[1] for x,y in zip(decoded,decoded[1:]))
    samples=np.frombuffer(command('ffmpeg','-v','error','-i',path,'-map','0:a:0',
                           '-f','f32le','-ar',str(RATE),'-ac','1','-'),dtype='<f4')
    t=np.arange(len(samples))/RATE
    bed=.018*np.sin(2*math.pi*165*t)+.009*np.sin(2*math.pi*247.5*t)
    residual=samples-bed
    measured_starts=[]
    for _,start,end,_ in decoded:
        first=round(start*RATE); last=round(end*RATE)
        crossings=np.flatnonzero(abs(residual[first:last])>.018)
        assert crossings.size and crossings[0]/RATE < .10
        measured_starts.append(round(start+crossings[0]/RATE,3))
        assert np.max(abs(residual[last:last+int(.05*RATE)]))<.035
        bell=residual[round((start-.43)*RATE):round((start-.33)*RATE)]
        tone=np.exp(-2j*math.pi*880*np.arange(len(bell))/RATE)
        assert abs(np.sum(tone*bell))/len(bell)>.009
    mask=(t>30.40)&(t<30.90)
    correlation=np.corrcoef(bed[mask],samples[mask])[0,1]
    assert correlation>.98
    records[lang]={'lines':len(decoded),'decoded_frames':744,'voice_onsets_s':measured_starts,
                   'end_bed_correlation':round(float(correlation),5)}
delta=max(abs(a-b) for a,b in zip(records['en']['voice_onsets_s'],records['es']['voice_onsets_s']))
assert delta < .1
records['max_onset_difference_s']=round(delta,3)
print(json.dumps(records,indent=2))
