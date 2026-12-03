"""Rebuild the original narration and captioned clips using FFmpeg with libflite and libass."""
import json
import math
import textwrap
from pathlib import Path
import subprocess
import wave

OUT = Path(__file__).resolve().parent
BUILD = OUT / "build"
BUILD.mkdir(exist_ok=True)
SCENES = [
    ("One trip, two speeds", "What is the average speed over a two kilometer round trip?"),
    ("1 km out / 1 km back", "On the way out you walk at three kilometers per hour. On the way back you walk at six."),
    ("20 min + 10 min", "The first kilometer takes twenty minutes. The second takes ten."),
    ("2 km in 30 minutes", "Two kilometers in half an hour gives four kilometers per hour."),
    ("Average by time", "Each kilometer has the same length, but the slower leg takes twice as long."),
]

def ff(*args):
    subprocess.run(["ffmpeg","-v","error","-y",*map(str,args)],cwd=BUILD,check=True)

def timestamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def duration(path):
    with wave.open(str(path),"rb") as audio:
        return audio.getnframes()/audio.getframerate()

def main():
    timings = []
    time = 0
    for index, (title,words) in enumerate(SCENES):
        (BUILD/"words.txt").write_text(words)
        (BUILD/"title.txt").write_text(title)
        audio = BUILD/f"{index}.wav"
        ff("-f","lavfi","-i","flite=textfile=words.txt:voice=slt","-af","apad=pad_dur=0.22","-ar","48000",audio)
        # Match scene ends to whole video frames.
        frames = math.ceil(duration(audio)*25)
        length = frames/25
        label = f"drawtext=text='PACE NOTES  /  {index+1} of 5':fontsize=23:fontcolor=0x8ed4c5:x=(w-tw)/2:y=96"
        heading = "drawtext=textfile=title.txt:fontsize=48:fontcolor=white:x=(w-tw)/2:y=(h-th)/2"
        ff("-f","lavfi","-i","color=c=0x172536:s=960x540:r=25","-i",audio,"-vf",label+","+heading,
           "-af","apad","-t",length,"-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-c:a","pcm_s16le",f"{index}.mkv")
        timings.append((time,length,words))
        time += length
    (BUILD/"list.txt").write_text("".join(f"file '{i}.mkv'\n" for i in range(len(SCENES))))
    ff("-f","concat","-safe","0","-i","list.txt","-c:v","copy","-c:a","aac","-movflags","+faststart",OUT/"source.mp4")
    selected = timings[2:4]
    srt = []
    for i,(start,length,words) in enumerate(selected):
        srt += [str(i+1),timestamp(start-selected[0][0])+" --> "+timestamp(start-selected[0][0]+length),
                "\n".join(textwrap.wrap(words, width=32)),""]
    (BUILD/"clip.srt").write_text("\n".join(srt)+"\n")
    start = selected[0][0]
    length = sum(x[1] for x in selected)
    for name,w,h in [("vertical",540,960),("square",540,540)]:
        # Preserve the entire original teaching diagram when adapting the aspect ratio.
        style="FontName=DejaVu Sans,FontSize=16,Outline=1.2,MarginV=23"
        filters=f"scale={w}:-2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:0x172536,subtitles=clip.srt:force_style='{style}'"
        ff("-ss",f"{start:.3f}","-i",OUT/"source.mp4","-t",f"{length:.3f}","-vf",filters,"-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",OUT/(name+".mp4"))
    manifest=dict(source="source.mp4",start=round(start,3),end=round(start+length,3),method="content",reason="These sentences give the two travel times, then use their sum to derive the average speed. The source has no viewer-retention data.",captions=[x[2] for x in selected],formats=["vertical.mp4","square.mp4"])
    (OUT/"selection.json").write_text(json.dumps(manifest,indent=2)+"\n")

if __name__=="__main__":
    main()
