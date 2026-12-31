# Building and reviewing the English patch

## Setup

Use 64-bit Python 3.11 on Windows. Install Arial Bold, Arial Bold Italic and Arial Narrow Bold through a licensed source. The tools look up the fonts by filename. From the project root in PowerShell, with your Python environment active, run

```powershell
python -m pip install Pillow==13.0.0 numpy==2.4.6 av==18.1.1 capstone==5.0.9 pyxdelta==0.3.0
New-Item -ItemType Directory -Force work/output,work/source
$env:PYTHONIOENCODING='utf8'
```

Use a clean Japanese T27901M V1.003 dump. Put exactly three original 2352-byte-sector tracks in `work/output`. Filenames must end in `(Track 1).bin`, `(Track 2).bin` and `(Track 3).bin`. Keep your cue and an unmodified backup. Compare the hashes in [the disc notes](debug_tools.md) in track order.

```powershell
Get-FileHash 'work/output/*Track *).bin' -Algorithm SHA256
python tools/strip_jp.py --restore-inputs
python tools/script.py --write
```

Restoration creates missing English files from [the input exports](../work/translation/en/assets). Existing edits are preserved. To review an updated export from another contributor, use a fresh checkout or back up your local edits before restoring. The extraction step writes the original script and file inventory under the ignored `work/source` directory.

## Review and edit

For the Tulip tutorial, compare ID `010-2A5F` in the local `work/source/scripts.json` with the same ID in [scenes.en.json](../work/translation/en/scenes.en.json). The corresponding editable line starts with `2A5F` in `work/translation/en/010a.txt`. Keep the hexadecimal offset and the control tokens. Edit the working text and regenerate the records. Editing a generated record alone loses the change on the next export.

Use `tutorial.txt` for training, `alerts.txt` for resident messages and `interface.json` for graphics labels. Check the source meaning, read the dialogue in the speaker's voice, then proofread spelling, line breaks and substitutions. For movie edits, follow the tuning notes in [debug_tools.md](debug_tools.md). Optional movie capture checks use OpenCV.

```powershell
python tools/strip_jp.py --write --export-inputs
python tools/scenes.py --write
python tools/executable.py --write
python tools/resident.py --write
python tools/status.py --write
python tools/status.py 010
```

Run `python tools/interface.py --write` after a texture layout change. Inspect its local previews. Review any pending IDs and check free space before building. For translation files, stage only the English `*.en.json` exports. Never commit the Japanese script, game files, generated video, VMUs or builds.

## Build and verify

```powershell
python tools/build.py --write
python tools/test_build.py
```

Run with assertions enabled. An uncached build re-encodes the movie captions. Keep the console open until verification finishes. The build writes the GDI, data track and DCP into `work/output`. The GDI uses the original first two tracks. Each build replaces the shared English data track, so keep separate build directories for comparisons. Give changed game builds a new 0.x.y version in `tools/build.py` and update the changelog.

The builder decodes each delta against the corresponding original file and verifies its contents. The tests also check the patched disc, display widths and movie packet structure. Starting with 0.8.0 the builder removes pyxdelta application headers containing build paths and uses fixed ZIP timestamps. The published DCP also carries a ZIP comment with verified disc identities for Retro Trans Automatic. Compare the game file tree when testing a GDI rebuilt by Universal Dreamcast Patcher, since its track layout can differ from the local image. The reference 0.1.31 English data track has SHA-256 `a0315c8a4c4f0b0743beccb048b43d16ce6bdd04ca7dfea8739f0fe6ea896df3`.

Cold boot in Flycast with a disposable VMU. Verify the selected scene, advance past it and inspect nearby menus. The project has tested Flycast with muted audio. Physical console behavior is unverified.
