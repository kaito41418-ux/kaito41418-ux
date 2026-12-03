# Pace Notes clipping demo

A short narrated example about average speed. The speaker walks one kilometer at 3 km/h and one at 6 km/h. The excerpt follows the calculation from the two travel times to the 4 km/h result.

| File | Purpose |
| --- | --- |
| [Original video](source.mp4) | Five-part lesson with the full narration |
| [Vertical clip](vertical.mp4) | 540 × 960, with open captions |
| [Square clip](square.mp4) | 540 × 540, with open captions |
| [Selection record](selection.json) | Start, end, transcript, and reason for the edit |

The excerpt starts at 8.84 s and ends at 17.48 s. Each export contains 216 frames at 25 fps and AAC audio. Both were decoded end to end with FFmpeg. The original contains no retention data. The cut points in this fixture were selected from its timed narration.

## Rebuild

Run `python demo.py` with Python 3 and FFmpeg built with libflite, libass, libx264, and drawtext. The script generates the original spoken audio and graphics, then renders the two cuts. It needs no account, source footage, or network access.
