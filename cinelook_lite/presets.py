# SPDX-License-Identifier: GPL-3.0-or-later

"""2 Free Hollywood-Grade Real-Time Cinema Film Looks for CineLook 5 Lite."""

PRESETS = {
    "KODAK_2383": {
        "label": "Kodak 2383 Cinema",
        "description": "Classic Hollywood teal-and-orange print film curve, warm bloom, velvety shadows & fine 35mm grain",
        "lift": (0.96, 1.00, 1.04, 1.0),
        "gamma": (1.03, 1.00, 0.96, 1.0),
        "gain": (1.12, 1.03, 0.90, 1.0),
        "saturation": 1.16,
        "contrast": 0.14,
        "brightness": 0.02,
        "bloom_strength": 0.62,
        "bloom_threshold": 0.75,
        "bloom_size": 0.72,
        "bloom_tint": (1.0, 0.76, 0.48, 1.0),
        "flare_strength": 0.18,
        "flare_threshold": 1.0,
        "flare_tint": (1.0, 0.80, 0.55, 1.0),
        "dispersion": 0.008,
        "vignette": 0.34,
        "grain": 0.14,
        "sharpen": 0.12,
    },
    "ANAMORPHIC_SCIFI": {
        "label": "Anamorphic Sci-Fi",
        "description": "Iconic horizontal cinema-blue anamorphic lens streaks, deep teal shadows & chromatic dispersion",
        "lift": (0.94, 1.00, 1.08, 1.0),
        "gamma": (0.96, 1.01, 1.06, 1.0),
        "gain": (1.06, 1.06, 1.10, 1.0),
        "saturation": 1.18,
        "contrast": 0.16,
        "brightness": 0.01,
        "bloom_strength": 0.48,
        "bloom_threshold": 0.75,
        "bloom_size": 0.65,
        "bloom_tint": (0.45, 0.86, 1.0, 1.0),
        "flare_strength": 0.95,
        "flare_threshold": 0.70,
        "flare_tint": (0.18, 0.76, 1.0, 1.0),
        "dispersion": 0.018,
        "vignette": 0.38,
        "grain": 0.10,
        "sharpen": 0.16,
    },
}

PRESET_ITEMS = [
    (key, data["label"], data["description"])
    for key, data in PRESETS.items()
]
