# A birthday in common?

[Watch the 31-second Spanish dub](es.mp4?raw=true) · [English original](en.mp4?raw=true) · [Spanish subtitles](es.srt) · [English subtitles](en.srt)

In a room of 23 people, how likely is a shared birthday? The chart and narration use 365 independent, equally likely birthdays. The probability that at least two match is one minus the probability that all birthdays differ, about 50.73%.

This example uses an original chart, an original four-line script and stock voices. Each language has its own spoken track and switchable subtitle track. There is a two-note background bed throughout the video and a short bell before each line. Both come from the same original stem. The figure is labeled in the spoken language.

## Checking the files

The verifier decodes both delivered MP4s, extracts their subtitle tracks, checks all four speech onsets against the actual audio and tests for the bells and the background bed. The largest onset difference between languages in this export was 58 milliseconds. Both videos contain 744 frames. The lines end before the following line starts. The [verification output](verification.json) and [cue timings](timings.json) accompany the files.

Run with FFmpeg, FFprobe, Python and NumPy installed.

```sh
python verify.py
```

## Transcription and translation

Vosk transcribed the finished English and Spanish mixes without prompts. It located all four lines. It heard the brand name “Atlas” as “godless” in the English recording. The original script and glossary give the correct spelling, which carries into the Spanish narration and subtitles. The Spanish recognizer recovered “atlas” and the final probability comparison, with some errors in other words. Both raw recognition files are included. The Spanish translation was prepared for this sample. The timing checks measure alignment and a second recognizer is an additional spot check of the audio. The sample has no independent human translation review.

To repeat recognition, download and unpack the small English and Spanish models from the [Vosk model catalog](https://alphacephei.com/vosk/models).

```sh
python -m pip install vosk
python transcribe.py en.mp4 /path/to/vosk-model-small-en-us-0.15
python transcribe.py es.mp4 /path/to/vosk-model-small-es-0.42
```

## Rendering a new copy

The build uses FFmpeg with Flite, the Open Sans font, Pillow, NumPy and SciPy. The English voice is Flite SLT. The Spanish voice is Piper davefx-medium, trained on a CC0 dataset. Place the [ONNX model and its configuration](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium) in the same directory. This sample uses a separate background stem and stock voices. Rendering again can slightly change the synthesized voice timing.

```sh
python -m pip install piper-tts==1.8.0 Pillow numpy scipy
python build.py --model /path/to/es_ES-davefx-medium.onnx
python verify.py
```
