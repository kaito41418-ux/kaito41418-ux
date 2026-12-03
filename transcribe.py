"""Recognize speech from a finished video with a local Vosk model, without a prompt."""
import argparse
import json
import subprocess

from vosk import KaldiRecognizer, Model, SetLogLevel

ap=argparse.ArgumentParser()
ap.add_argument('video')
ap.add_argument('model')
args=ap.parse_args()
SetLogLevel(-1)
rec=KaldiRecognizer(Model(args.model),16000)
rec.SetWords(True)
pcm=subprocess.check_output(['ffmpeg','-v','error','-i',args.video,'-map','0:a:0',
                             '-ar','16000','-ac','1','-f','s16le','-'])
segments=[]
for start in range(0,len(pcm),8000):
    if rec.AcceptWaveform(pcm[start:start+8000]):
        segments.append(json.loads(rec.Result()))
segments.append(json.loads(rec.FinalResult()))
print(json.dumps([{'start_s':s['result'][0]['start'],'end_s':s['result'][-1]['end'],
                   'raw':s['text']} for s in segments if s.get('result')],indent=2))
