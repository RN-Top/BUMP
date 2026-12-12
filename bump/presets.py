"""Starter beat patterns. Steps are 1 to 16."""

ALL = list(range(1, 17))
EIGHTHS = [1, 3, 5, 7, 9, 11, 13, 15]

PRESETS = {
    "Dirty South": {
        "bpm": 72,
        "steps": {
            "808": [1, 4, 9, 11, 12],
            "Kick": [1, 4, 9, 11],
            "Snare": [5, 13],
            "Clap": [13],
            "Hat": EIGHTHS,
            "Open Hat": [15],
        },
    },
    "Trap": {
        "bpm": 140,
        "steps": {
            "808": [1, 8, 11],
            "Kick": [1, 8, 11],
            "Clap": [9],
            "Hat": ALL,
        },
    },
    "90s Boom Bap": {
        "bpm": 92,
        "steps": {
            "Kick": [1, 8, 11],
            "Snare": [5, 13],
            "Hat": EIGHTHS,
            "Open Hat": [16],
        },
    },
    "Midwest Bounce": {
        "bpm": 98,
        "steps": {
            "808": [1, 7, 9, 15],
            "Kick": [1, 7, 9, 15],
            "Snare": [5, 13],
            "Clap": [5, 13],
            "Hat": [1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15],
            "Open Hat": [16],
        },
    },
    "Miami Freestyle": {
        "bpm": 118,
        "steps": {
            "808": [1, 7, 11],
            "Kick": [1, 7, 11],
            "Snare": [5, 13],
            "Clap": [5, 13],
            "Hat": ALL,
        },
    },
    "80s Synthwave": {
        "bpm": 108,
        "steps": {
            "Kick": [1, 5, 9, 13],
            "Snare": [5, 13],
            "Clap": [5, 13],
            "Hat": EIGHTHS,
            "Open Hat": [16],
        },
        "synth": {
            "sound": "80s Saw Lead",
            "root": "A",
            "scale": "Minor",
            "oct": 3,
            "len": 2,
            "rows": {
                0: [1, 11],
                2: [3],
                4: [5, 13],
                7: [7],
                5: [9],
                3: [15],
            },
        },
    },
    "Empty": {
        "bpm": 120,
        "steps": {},
    },
}
