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
  - *Build it around my beat* uses your whole beat
    (made or uploaded): each part of the song follows
    the matching stretch of your beat (up to 30 s per
    part, an ElevenLabs limit), looping if the song is
    longer.
  - *Use my exact beat as the music*: the AI's vocals
    are split out and laid over your full beat, so the
    music is your beat start to finish (extra credits
    for splitting).
  - *Sing it in my voice* takes the sung vocal out,
    turns it into your saved voice and mixes it back.

  **Lyrics formatting:** sections can be written as
  `[Verse 1]`, `**[Verse 1]**`, `### Verse 1`,
  `Chorus:` or `Verse 2 (Her)`. `#` title lines and
  long notes in parentheses (like BPM or instrument
  notes) are not sung; short ad-libs like `(yeah)`
  are. Long lines wrap automatically. Each line gets
  enough time for its words, and songs over 5 minutes
  shrink evenly instead of losing the ending.

  **Write with Claude:** room for a whole song (about
  3,000 words); if it runs long it keeps going
  automatically, and the text wraps on phones.
- **Beat** – 16-step grid for 808, Kick, Snare, Clap,
  Hat and Open Hat. BPM, bars, swing, 808 note and
  length, a mixer and presets (incl. 80s Synthwave).
  Plus the **SYNTH-80 keyboard** (see below).
  **Upload your own beat** (WAV, MP3, M4A, AAC, OGG,
  FLAC, up to 6 minutes): it replaces the grid beat
  everywhere – the beat player, the Booth, mixing and
  *Build it around my beat*. Your keyboard notes can
  play over it (set BPM to your beat's tempo).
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

## SYNTH-80 keyboard (Beat tab)

![BUMP7s SYNTH-80 keyboard](docs/keyboard.png)

A playable 80s-style synth that looks like real
hardware: wood end cheeks, a rainbow stripe, a green
LCD, hardware buttons with red LEDs, a row of LED
step lights and 3D keys that press down. You hear
each note the instant you touch it (Web Audio, in
your browser).

- **Keys:** 2 octaves, white and black keys, play
  chords with more than one finger, slide across
  keys. **Oct − / +** moves the octave.
- **Sounds:** 80s Saw Lead, Square Lead, Brass Stab,
  Soft Pad, Synth Bass, Bell Keys (pick above the
  keyboard).
- **LCD:** shows the sound, mode, BPM and how many
  notes you've played.
- **Modes:**
  - **Jam** – just play.
  - **Rec live** – your beat loops and the notes you
    play snap onto its 16 steps.
  - **Step** – one key per step, like an old Casio.
    **Rest** skips a step, **Undo** takes one back.
- **LED step lights:** red = steps with notes,
  yellow = where you are.
- **Send to beat** puts your notes into the beat, so
  they play in the beat player, the WAV download,
  the Booth and songs built around your beat.
- **Clear** empties the keyboard. Note length and
  the keyboard's level in the beat are set below it.
- **Note grid (fine-tune):** a step grid in your key
  and scale for editing notes by hand.

## Files

```
app.py                  starts the app
requirements.txt
packages.txt            ffmpeg (reads MP3/M4A uploads)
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
docs/keyboard.png       keyboard screenshot
bump/presets.py         starter beats
bump/audio_io.py        WAV read/write
bump/mixer.py           vocal + beat mix
bump/vocal_fx.py        vocal effects
bump/ui_vocal_fx.py     vocal effects panel
bump/ai_writer.py       blueprint + Claude
bump/voice.py           ElevenLabs calls
bump/songs.py           save/open song files
bump/ui_beat.py         Beat tab
bump/ui_upload.py       upload your own beat
bump/decode.py          reads uploaded audio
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
