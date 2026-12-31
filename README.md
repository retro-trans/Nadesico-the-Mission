# Martian Successor Nadesico: The Mission — translation project

An English fan translation of the Japanese Dreamcast game *Kidou Senkan Nadesico: Nadesico the Mission*. The supported disc is **T27901M, V1.003**.

## Contribute

Help proofread dialogue, check the crew's voices and test optional scenes. Share findings on [Discord](https://discord.gg/nZBZfTDfCP). For a bug report, include the build number, mission, choices leading up to the problem and a screenshot. Mention your emulator or console and whether you loaded an existing save.

## Play it

**No patch has been published yet.** The current local build is **0.1.31**. It translates dialogue, menus, battle commands and movie captions. Voices and songs remain in Japanese. Some original artwork, logos and credit nameplates retain Japanese text.

### Apply

| Source | Local patch produced by the build |
| --- | --- |
| Japanese Dreamcast GD-ROM T27901M V1.003, three raw BIN tracks | `Nadesico-English-0.1.31.dcp` |

Use a clean dump of your own game. Check the [track hashes](docs/debug_tools.md) before building. The [build guide](docs/BUILD.md) explains how to generate the patch and a playable disc together. The builder checks all 280 file deltas against the original files. External DCP installation remains unverified.

For Flycast, open `work/output/English-0.1.31.gdi` with the generated `English-track03.iso` and original Track 1 and Track 2 BINs beside it. Cold boot with a backup of your VMU. Earlier English Earth saves loaded in testing. Avoid emulator states from older builds. Later saves and original consoles still need testing.

## Check the translation

After setup, run `python tools/status.py 010` to see the inserted count, available bytes and pending IDs for the Tulip script block. Compare the English rows to the locally extracted originals using the [review instructions](docs/BUILD.md#review-and-edit). Check the result in the game, especially when a line includes a name or variable.

## Translate it

Start with the [editing and build guide](docs/BUILD.md). Restore the English working files, extract the source locally, edit the relevant line and regenerate the English exports. Review meaning first, then clarity and character voice, then spelling, punctuation and line breaks. Keep original Japanese dialogue out of Git.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English script records, executable messages and editable input exports |
| [work/glossary](work/glossary) | Names, items, skills and recurring terms |
| [work/ui](work/ui) | Menu geometry, texture coordinates and credit positions |
| [tools](tools) | Extraction, graphics, subtitles, patch building and tests |
| [docs](docs) | Build notes, coverage inventories and change history |

## Using these tools

The tested setup uses Python 3.11 on Windows, Pillow, NumPy, PyAV, Capstone, pyxdelta and locally installed Arial Bold, Arial Bold Italic and Arial Narrow Bold. See [setup](docs/BUILD.md#setup) for dependencies. Once the inputs are ready, run the following from the repository root.

```powershell
python tools/build.py --write
python tools/test_build.py
```

## Do not sell this

Supply your own copy of the game. Noncommercial forks, changes and further translations are welcome with credit. The original tools use PolyForm Noncommercial 1.0.0. The translation and documentation use CC BY-NC 4.0. See [LICENSE.md](LICENSE.md) for attribution, scope and exclusions.

## Credits

- **pow** leads the project.
- OpenAI Codex assisted with translation, editing, tool development and automated playtesting.
- Flycast provided Dreamcast emulation. PyAV, Pillow, NumPy, Capstone and pyxdelta support the build and analysis tools.
- The project uses locally installed Arial Bold, Arial Bold Italic and Arial Narrow Bold. The font files are supplied separately by their licensors.

## Status

All **11,578 static script entries** across 146 blocks have English text. The other 121 extracted locations are runtime speaker fields. The executable inventory has no pending entries. There are 203 spoken subtitle cues across 17 movies. See the [script](docs/script-status.json), [executable](docs/executable-status.json) and [movie](docs/movie-status.json) inventories.

The 30 automated tests passed on 0.1.31. Flycast checks across 0.1.30 and 0.1.31 covered the training simulation, first Earth victory, Tulip battle, defeat and recovery, and VMU save and reload. Complete human proofreading, optional branches, endings and hardware testing remain open. See the [changelog](docs/CHANGELOG.md).
