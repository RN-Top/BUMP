# BUMP7s

A hybrid AI music studio with real producer control.
Program your own beat, write the song, record over it
from your phone, and put a voice on it: your own
cloned voice, or one the AI creates from a description.

Runs on Streamlit Community Cloud. No torch, no GPU.
Beats are made with NumPy; voice work runs in the
ElevenLabs cloud.

## Tabs

- **Beat** – 16-step grid for 808, Kick, Snare, Clap,
  Hat and Open Hat. BPM, bars, swing, 808 note and
  length, a mixer, and presets (Dirty South, Trap,
  90s Boom Bap, Midwest Bounce, Miami Freestyle).
  The beat loops seamlessly and downloads as WAV.
- **Lyrics** – song title, style tags, production
  notes, and Intro / Verse / Hook / Bridge / Outro.
  Builds a song blueprint you can download. Optional
  Claude help writes original lyrics into a section.
- **Booth** – play the beat and record your take with
  the iPhone mic, with your lyric sheet on screen
  (pick a section and text size). Two modes:
  - *Headphones*: full beat, cleanest take.
  - *Phone speaker*: no headphones needed, but the
    beat leaks into the mic, so takes sound muddier.
    You hear a quiet guide beat (no 808), and a
    noise gate cuts bleed between your lines.
  The mix always uses the full, clean beat. Adjust
  levels and offset, then download.
- **Voice** – two ways to get a voice:
  - *Learn my voice*: record clean samples with
    nothing playing out loud, and clone your voice.
  - *Describe a voice*: type what you want, like
    "ethereal female, soft Irish lilt", hear previews
    and save one.
  Then convert your take into that voice and mix it.
- **Songs** – save everything (grid, settings, lyrics,
  take, mix) as one `.bump7s.zip` file and open it
  again later.

## Files

```
app.py                  starts the app
requirements.txt
secrets_example.toml    which keys to add
.streamlit/config.toml  dark theme
bump/__init__.py
bump/theme.py           studio look
bump/keys.py            API keys
bump/synth.py           drum sounds
bump/sequencer.py       grid to audio
bump/presets.py         starter beats
bump/audio_io.py        WAV read/write
bump/mixer.py           vocal + beat mix
bump/ai_writer.py       blueprint + Claude
bump/voice.py           ElevenLabs calls
bump/songs.py           save/open song files
bump/ui_beat.py         Beat tab
bump/ui_lyrics.py       Lyrics tab
bump/ui_booth.py        Booth tab
bump/lyric_sheet.py     lyrics shown in the Booth
bump/ui_voice.py        Voice tab
bump/ui_design.py       Describe a voice
bump/ui_songs.py        Songs tab
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (`RN-Top/BUMP`).
2. On share.streamlit.io, create an app from the
   repo, branch `main`, main file `app.py`.
3. In the app's Settings > Secrets, paste the lines
   from `secrets_example.toml` with your real keys.

The beat grid, lyrics, booth and song saving all work
with no keys. Claude needs `ANTHROPIC_API_KEY`.
Voice cloning, voice design and conversion need
`ELEVENLABS_API_KEY` (cloning needs a paid plan).

## Notes

- Streamlit Cloud forgets files when it restarts, so
  save songs with the Songs tab and keep the file.
- iPhone Safari may pause or quiet the beat while the
  mic records. Fix timing with the Offset slider.
- Without headphones, expect a muddier take.
  Headphones give the cleanest sound.
- Only clone a voice that is yours or that you have
  permission to use.
