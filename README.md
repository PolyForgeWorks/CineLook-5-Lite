# CineLook 5 Lite v2.0 (Free Blender 4.2 – 5.3+ Extension)

![CineLook-5-Lite 2027 Showcase](images/cinelook_2027_hero.jpg)

Real-time GPU Viewport Compositor film grading, calibrated **AgX False Color Exposure Meter**, and **Interactive Split-Screen Wipe** for Blender 4.2 – 5.3+ (EEVEE Next & Cycles).

![CineLook 5 v2.0 Real-Time Viewport Modes](images/cinelook_v2_qa_grid.png)

## What's New in v2.0.0

- **Real-Time Viewport AgX False Color Exposure Meter (+ Legend HUD)**: Maps linear luminance through `log2(Y / 0.18)` EV stops into 10 calibrated ARRI/EL-Zone style bands (**Green = 18% Middle Grey**, **Pink = +1.2 EV Skin Sweet Spot**, **Purple = Crushed Black**, **Red = Clipped Highlight**) with a built-in 3D Viewport color-key bar.
- **Interactive Before / After Split-Screen Wipe (`0% – 100%`)**: Drag a live divider inside Blender's 3D Viewport Compositor to compare RAW vs. Graded frames directly.
- **4D Per-Frame Animated 35mm Film Grain**: Uses 4D Noise driven by `#frame` so grain moves naturally every frame during animation playback and renders.
- **3 Free Cinema Film Stocks**: `Kodak 2383 Cinema`, `Anamorphic Sci-Fi`, and `35mm Silver Noir`, with full 3-Way Lift/Gamma/Gain, optical halation/bloom, lens flares, dispersion, and vignette sliders.

## Free Lite vs. Pro v2.0

| Feature | **Lite v2.0 (Free, GPL-3.0)** | **Pro v2.0 ($14.25 w/ code `CINE25`)** |
| :--- | :---: | :---: |
| Real-Time AgX False Color Exposure Meter + HUD | Included | Included (+ Raw/Graded Source Toggle) |
| Interactive Split-Screen Before/After Wipe | Included | Included |
| 4D Animated Per-Frame 35mm Film Grain | Included | Included |
| Cinema Film Stocks | 3 Core Stocks | **10 Studio Stocks** (+16mm Halation, Cyberpunk Neon, ArchViz, Desert Epic, Emerald, Fuji Velvia 50, Bleach Bypass) |
| Highlight Zebra Clipping & Shadow Crush Monitor | — | Included |
| Per-Camera Auto-Switching Looks (supports Timeline Markers) | — | Included |
| Cinema Aspect Letterbox (`2.39:1`, `2.00:1`, `1.85:1`, `1:1`) | — | Included |
| 1-Click `33x33x33` `.cube` 3D LUT Exporter & `.json` Presets | — | Included |

- **Download Free Lite v2.0.0**: [Latest Release](https://github.com/PolyForgeWorks/CineLook-5-Lite/releases/latest)
- **Upgrade to CineLook 5 Pro v2.0 (25% OFF — `$14.25`)**: [Gumroad (`CINE25`)](https://polyforgeworks.gumroad.com/l/rhbkbk/CINE25)
- **Live Interactive Showcase**: [polyforgeworks.github.io/#cinelook](https://polyforgeworks.github.io/#cinelook)

## Installation

1. Download `cinelook-5-lite-2.0.0.zip` from [Releases](https://github.com/PolyForgeWorks/CineLook-5-Lite/releases/latest).
2. In Blender 4.2 – 5.3+: `Edit -> Preferences -> Get Extensions -> Install from Disk...`
3. Open **3D Viewport -> Sidebar (`N`) -> `CineLook 5`**.

## Support & Bug Reports

Report bugs on [GitHub Issues](https://github.com/PolyForgeWorks/CineLook-5-Lite/issues) or email `codesummer369@gmail.com`.