# BUMP7s

A hybrid AI music studio with real producer control.
Program your own beat, write the song, record over it
from your phone, and put a voice on it: your own
cloned voice, or one the AI creates from a description.

Runs on Streamlit Community Cloud. No torch, no GPU.
Beats are made with NumPy; voice work runs in the
ElevenLabs cloud.

## Tabs

- **Song** – the main page, like Suno. Fill in:
  - *Song title*
  - *Style*: genre, mood, instruments
  - *Vocals*: how the singing should sound
  - *Lyrics*: the whole song in one box. Optional
    tags like [Verse 1] or [Hook] mark parts.
    (repeat x4) under the hook brings it back after
    each verse and the bridge, with at most two in
    a row at the end. The song order shows before
    you create, and you can keep your exact order.

  Tap **Create song** and ElevenLabs Music sings your
  lyrics in that vocal sound. Each part gets its own
  production (sparse intro, stripped-back verses, big
  hooks, a breakdown bridge, a biggest final hook), so
  it sounds like a real song, not one loop. Optional extras:
  - *Build it around my beat* uses the beat you made.
  - *Sing it in my voice* takes the sung vocal out,
    turns it into your saved voice and mixes it back.

  Claude can also help write lyrics.
- **Beat** – 16-step grid for 808, Kick, Snare, Clap,
  Hat and Open Hat. BPM, bars, swing, 808 note and
  length, a mixer and presets (incl. 80s Synthwave).
  **80s Keyboard**: a real piano keyboard you tap
  and play (2 octaves, 6 sounds: Saw Lead, Square
  Lead, Brass Stab, Soft Pad, Synth Bass, Bell Keys).
  *Jam* just plays, *Record live* records over the
  looping beat (notes snap to the grid), *Step* puts
  one note per step like an old Casio. *Send to beat*
  adds your notes to the beat. A note grid is there
  for fine-tuning.
- **Voice** – learn your voice (record samples with
  nothing playing out loud, with your lyrics, a
  practice script or your own text on screen to
  read or sing) or describe a voice, and
  save it for the Song and Booth tabs.
- **Booth** – record yourself over your beat with the
  lyric sheet on screen. Headphones give the cleanest
  take; phone speaker mode works but sounds muddier.
  **Vocal effects**: reverb, echo, doubles, octave-up
  and harmony layers, pitch, glitch, breathy air,
  lo-fi and stutter, with presets like Ethereal,
  Angel choir and Glitch robot. Mix and download.
- **Saved** – save everything as one `.bump7s.zip`
  file and open it again later.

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
bump/synthkeys.py       80s synth sounds
bump/ui_synth.py        80s keyboard section
bump/keyboard_component.py  keyboard <-> app link
bump/keyboard/index.html    the playable keyboard
bump/presets.py         starter beats
bump/audio_io.py        WAV read/write
bump/mixer.py           vocal + beat mix
bump/vocal_fx.py        vocal effects
bump/ui_vocal_fx.py     vocal effects panel
bump/ai_writer.py       blueprint + Claude
bump/voice.py           ElevenLabs calls
bump/songs.py           save/open song files
bump/ui_beat.py         Beat tab
bump/ui_lyrics.py       Song tab: title, style, lyrics
bump/lyrics_parse.py    splits lyrics into parts
bump/ui_create.py       Song tab: create + my voice
bump/song_plan.py       lyrics to song plan
bump/music.py           ElevenLabs Music calls
bump/ui_booth.py        Booth tab
bump/lyric_sheet.py     lyrics shown in the Booth
bump/voice_script.py    text to read while recording
bump/ui_voice.py        Voice tab
bump/ui_design.py       Describe a voice
bump/ui_songs.py        Saved tab
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (`RN-Top/BUMP`).
2. On share.streamlit.io, create an app from the
   repo, branch `main`, main file `app.py`.
3. In the app's Settings > Secrets, paste the lines
   from `secrets_example.toml` with your real keys.

The beat grid, lyrics, booth and song saving all work
with no keys. Claude needs `ANTHROPIC_API_KEY`.
Creating songs, voice cloning, voice design and
conversion need `ELEVENLABS_API_KEY` and a paid
ElevenLabs plan.

## Notes

- Streamlit Cloud forgets files when it restarts, so
  save songs with the Saved tab and keep the file.
- iPhone Safari may pause or quiet the beat while the
  mic records. Fix timing with the Offset slider.
- Without headphones, expect a muddier take.
  Headphones give the cleanest sound.
- Only clone a voice that is yours or that you have
  permission to use.
