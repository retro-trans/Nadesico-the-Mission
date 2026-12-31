# Nadesico debugging and build notes

The Japanese GD-ROM T27901M V1.003 boots 1ST_READ.BIN. The IP date is 19990717. The original Redump cue, archive and tracks remain untouched under work/output. SHA-256 in cue order

```
346c10ab32f69b3dbf79a00c0e4a06679532dd983cccc9c4b7669d7e17af616d
e4c4142ca19da74b88fc7e69e5a806fc701b02418218377976173115fa1853ab
9fe404832cb45ae090a5d51bf1ef7198bb9f08e228c01c05607e2cad25bbb9da
```

From PowerShell with Python 3.11, NumPy, Pillow, Capstone, pyxdelta 0.3.0 and the local Arial Bold, Arial Narrow Bold and Arial Bold Italic fonts

```powershell
$env:PYTHONIOENCODING='utf8'
python tools/disc.py
python tools/script.py 001
python tools/script.py --write
python tools/sh4.py 71e1a 71f08
python tools/font.py
python tools/strip_jp.py
python tools/strip_jp.py --write
python tools/scenes.py
python tools/scenes.py --write
python tools/executable.py --write
python tools/interface.py --write
python tools/build.py
python tools/build.py --write
python "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.2.gdi --root work/flycast
```

The preview commands omit --write. Script export is local only. The opening exporter regenerates opening.en.json from the glossary and six reviewed lines. Other translations belong in separate .en.json files keyed by block and hexadecimal original string offset with sha and en fields. Keep actual Japanese script out of tracked files.

## Script layout

Each of the 146 blocks occupies 0xc000 bytes. Three little-endian words give command byte count, pool byte count and 2. Commands contain opcode, flags and one word per argument, counted by the high opcode nibble. String offsets are relative to the pool. A 0xffff marker follows the pool. The importer sorts translated strings by size and appends them to the pool. If the tail is too small, it also reuses ranges belonging to translated strings. All recognized pointers are checked and the expected byte changes are reconstructed independently. Command positions stay fixed. Runtime pool capacity and branch behavior still need stress tests. The 5002 speaker argument appears to refer to a routine within the command stream. The 10A3 command supplies a display label.

## SH-4

Add 0x8c010000 to executable file offsets for breakpoints. Use break 0x8c081e1a then continue 30 and regs to inspect the string at r6 and coordinates r4/r5. Use clear to restore normal speed. The per-glyph function at 0x8c081b00 receives the two-byte character in r6. The main text routine recognizes 83b0, 8197 and 8196 as dynamic fields. Their precise gameplay meaning needs verification. The 24 and 16 pixel font sheets are packed high nibble first, with 1421 original glyphs each.

The experimental hook at file offset 71ee6 calls e8688, using otherwise invalid Shift-JIS lookup slots. It changes the horizontal advance for English codes only. It leaves the original height and dynamic-field routines alone. New font files occupy previously zero sectors at LBAs 48900 and 49116 in the local GDI. Extra font allocation, the lookup space, text object limits and disc placement need testing on hardware. No runtime RAM injection, hot reload or event skipping is enabled.

## Replay and inspection

The local headless checkout under work/flycast is at ed5094e3c6fe993c468fa64a7cc8a9a58f51fdc3. Use the actual revision from git rev-parse HEAD if it changes. Run the following from the project root.

```powershell
python tools/executable.py EX-08CE
python tools/executable.py --write
python tools/status.py 002
python tools/status.py --write
Get-Content tools/battle.txt | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.2.gdi --root work/flycast
```

The default headless profile is temporary with null audio. The replay enters one kana as a temporary name. Slot 1 is the combat experience question and slot 2 is the combat HUD. To inspect the name-entry interruption, see EX-08CEA4, referenced at file offset 5f7ec. Speaker storage is now in two 64-byte lookup gaps. The 0.1.1 executable patch uses two more gaps for the post-registration line and speaker. These changes need hardware validation. The English GDI uses the original first two tracks in the same folder and a new 2048-byte-sector data track. The DCP is a ZIP of per-file xdelta streams. Each delta is decoded against the corresponding untouched disc file during the full build and compared byte-for-byte. External patcher compatibility is untested.


## 0.1.2 specifics

Use Python without -O. The tools rely on assertions for integrity checks. Run python tools/test_build.py -v after the full build. Eight tests cover byte equality, the output script, DCP application to original files, and rejection of stale fingerprints, altered unrelated data, invalid pointers, token loss and overflow. Run tools/status.py --write to refresh docs/script-status.json. The free count is contiguous tail capacity, excluding reclaimable original strings.

Use numbered UTF-8 drafts under work/translation/en. The three-digit file prefix selects a block and each line starts with a four-digit hexadecimal offset and a space. The main exporter handles the initial tutorial and glossary. Run tools/scenes.py after it to handle numbered drafts and matches. English copies have source fingerprints. For source changes review original hashes before regenerating any copies. The full disc build requires the exact T27901M data-track SHA-256. Work on a different disc revision requires a fresh investigation.

The Help routine at 0x8c03f03c clears a 128-byte buffer. Text for 38 help entries uses the original 0x82260–0x82e43 file range and overflow slots in the SJIS mapping. Unit pointers are 132 bytes apart starting at file offset 0xe1640. Literal lookup gaps are now almost full. Do not use additional space in the table without checking all allocations. There is no change to SH-4 RAM size. Stock hardware has not been tested.

Use tools/options.txt for the Options screenshot. To replay the HUD help after the fresh boot route, pipe Get-Content tools/battle.txt,tools/help.txt into the headless controller with --root work/flycast. The tile coordinates are in work/ui/tiles.json. tools/pvr.py TITLE OP SC STC2 dumps local previews. tools/interface.py --write creates English previews and tile metadata. All seven textures preserve the headers, dimensions and 16-bit pixel formats.

## 0.1.3 combat strings

Run python tools/resident.py --write after changing alerts.txt. Use python tools/strip_jp.py --write and python tools/scenes.py --write for the script, then python tools/build.py --write, python tools/status.py --write and python tools/test_build.py -v. Recreate executable inventories and unit and help exports with python tools/executable.py --write. Use the same fresh boot command as for the HUD, piping tools/battle.txt followed by tools/auto.txt. Combat outcomes and camera timing vary. Advance and inspect past the last screenshot as needed.

At executable offset 719E4 the font setup call now targets a 44-byte SH-4 stub at offset E8CC8, in an unused area of the character map. The stub reads 8C2813B8, adds the original rebuilt bitmap length 193920, then walks pairs of destination addresses and font-relative offsets. A zero destination terminates the list. It tail-calls the original memset at 8C08BA28. Check that 8C019804 equals the loaded font pointer plus 193920 + 8 times the relocation count + 4. The 0.1.3 table contains 349 pairs and the file grows by 10110 bytes. The tool checks every old pointer and new string, bounds on disc, token order and a conservative 128-byte message limit with 13 double-byte characters per string substitution. Longer runtime substitutions and compact panels still need testing.

This assumes the game keeps the expanded font resident, has enough free heap, loads the complete file, and uses writable main RAM for the literals. Reinitialization, cache behavior, memory pressure in later battles, and loaders that truncate or repack the font are hardware risks. Keep the original disc and save backups. Never transfer emulator states between builds to validate the patch, since states include the previous executable and data.

## 0.1.4–0.1.6 changes

Run python tools/interface.py --write to refresh the UI manifest and local previews, followed by the export and build steps above. The PVR renderer now handles 1555 tiles and 4444 captions. It uses original texture dimensions and UV coordinates. Disc verification indexes exact filenames within each directory. DCP members retain their path relative to the disc root. Use tools/continue.txt, tools/name-max.txt or tools/battle.txt followed by tools/repair.txt for three separate silent cold boots.

In 0.1.6 the six-row, fifteen-column keyboard maps executable file offset E0AAC to UV pairs at E0794. Preserve index 36 as an ideographic space because file offset 5F2C4 reads it as padding. The keyboard preserves five original space positions. Text insertion uses the same private double-byte codes as the dialogue. Existing Japanese VMU names, game code looking for specific names, and any external readers may behave differently. The selected Yes/No labels use two 24- or 16-pixel cells per answer in 88A0–88A3. These formerly unused glyph slots sit outside the variable-width code range. Each English answer has a fixed highlight background with no overlapping transparent advance.

The resident table now begins 194432 bytes from the start of NADE16.FON and has 565 pointers. The first message follows the four-byte sentinel. NADE24.FON uses 437472 bytes and NADE16.FON uses 213406 bytes with messages. Validate memory on hardware and in late missions. The script extractor follows inline name assignments, including 023-0A57. The executable-status report is regenerated by tools/status.py --write. Unrecognized or inline text may be missing from this candidate list.

## 0.1.9 script reference audit

Block 000 has seven 201B commands at 17F4 through 197E. Their first operands match all seven stage labels used by the 2013 menu at pool offsets 083C through 087E. The second operands are 10, 60, 60, 30, 10, 30 and 60. The script tool now tracks both uses of each label. The first-reference coverage table still counts each once. The 201B behavior is inferred from the repeated offsets. Test with the debug menu before assuming the display timing. Numerical overlap alone is insufficient evidence for patching operands. For example all 8,405 values above 255 in the first operand of 5002 point to command boundaries relative to byte 6, including 35 that also match text offsets.

## 0.1.17 movies and briefing

With PyAV 18.1.1 installed in work/deps and Windows Arial Narrow Bold available, run python tools/tune.py after changing anime labels. Pass a stem such as AN_13 to limit the run. Inspect the output for Failed and require zero oversize pictures for each movie. Cached video in work/source is keyed to input video bytes, renderer, captions, quantizers, font and PyAV version. Original black hold frames at the end of AN_13 fit only when preserved. Run python tools/interface.py --write, python tools/resident.py --write, python tools/status.py --write, python tools/build.py --write and python tools/test_build.py in that order. The disc test decodes every edited picture and compares nonvideo packets and picture header positions with the source.

Run python tools/stages.py after building to assemble the ten maps from the disc into work/source. Each STAGE DAT has a 24-byte header, width times height little-endian 32-bit tile indices and one extra byte per cell. The zero-based indices address a 21 by 10 array of 48-pixel tiles.

For the cold boot, pipe Get-Content tools/movie-route.txt,tools/auto.txt to the muted Flycast skill launcher with a fresh output directory. Run python tools/check_vwf.py work/test56 20 after capture 46. For the longer route pipe python tools/briefing.py to the launcher seeding slot 3 and the corresponding VMU from the cold boot. The commands match the concatenated input logs of tests 36-39, 42-47, 49 and 51 with intervening saves and loads omitted. Check the two briefing choices before relying on later frame numbers.

## 0.1.19 proficiency panel

Executable file offset 4E59E stores the graphic ID at SP+40. At 4E5AE r9 becomes SP+24. The number routine at 4E62A uses width 3. The append call at 4E632 uses the literal at 4E6D8, the pointer for EX-0859DC. At 4E698 the cleanup loop starts at SP+40. Test67 frames 16-23 show the original problem. The first two active objects in test61 had positions (184,44) and (192,32) at 8C274EF4 and 8C274F30. Test73 frame 1 and frame 6 are diagnostic comparison images. The disc fix is an ordinary English resource change with no special emulator behavior. The replay in briefing.py now saves slot 8 before the battle and slot 9 before the tally.

## Movie checks and long replay

Use python tools/audit.py --cuts for the silent dense scan. Optional file arguments use full disc paths like /OPENING.SFD. Sheet cells are row-major, ten across and twelve down. The index is work/source/audit/cuts.json. Use python tools/tune.py OPENING after changing the opening captions. The game stretches 320 by 480 footage horizontally and crops several pixels at each side. Watch the full opening without pressing Start to test this.

On 0.1.19 test76 reached the ship briefing again at slot 8. To follow that branch, inspect the logs of tests 77, 78, 79, 81, 83 and 84. Select the Aestivalis after the Nadesico to unlock That's all. At Move, go up twice then right once. Results are visible in test84 after the second battle. Timing varies even on repeated cold boots.

## Spoken film dialogue and the save probe

Use a separate Python 3.12 virtual environment under work/source/asr-env with faster-whisper 1.2.1, PyAV 19.1.0 and NumPy. From the repository root, run work/source/asr-env/Scripts/python.exe tools/listen.py. The initial run downloads the medium model into work/source/asr-model. The program reads ADX locally and writes source-language timing drafts under work/source/speech. Never commit these drafts. Use the normal project Python with work/deps for building.

The English cues in work/translation/en/speech.json use display frame numbers starting at zero, with the end exclusive. A vertical bar splits two lines. The optional fourth and fifth elements set the top row and horizontal center in a 320 by 240 frame. Compare each line to the source audio, check names against the glossary and edit for reading speed. Automatic transcripts miss speech. Check changes against docs/movie-status.json and update the cue IDs if timings move.

Run python tools/tune.py with edited movie stems or no arguments for the full set. Check for Failed in its log. PE01, PE03 and PE05 use fixed settings unless a levels file exists. Then run the resident, status, build and test steps above. The movie tests compare each source fingerprint, verify video layout and nonvideo bytes, decode the edited pictures and check contrast on all subtitle lines. For 0.1.23 use python tools/check_vwf.py work/test91 20.

Run python tools/save_probe.py only after building. This creates a separate copy in work/source with its own data track. The jump at offset 0xEE in block 001 calls the original save question before changing to block 002. This tests the UI but cannot prove normal campaign progression or that a save made here has a valid story position. Never distribute Probe.gdi or use an existing player VMU.

## Movie playback checks in 0.1.24

Use a fresh test directory for each run. The diagnostic copy is stored under work/source. A directory alias makes the game load an ending or cutscene instead of PE01. It only changes the PE01 sector and length in the probe. Launch the test with the same Flycast skill profile. The launcher saves into isolated folders with sound muted.

    python -u tools/movie_probe.py CH01/AN_02 CH02/AN_03 CH03/AN_04 CH03/AN_05 CH03/AN_06 CH04/AN_07 CH04/AN_08 CH04/AN_09 CH04/AN_10 CH04/AN_11A CH04/AN_11B CH04/AN_11C CH02/AN_12 CH02/AN_14 CH02/AN_15 CH04/STUFF
    python tools/check_movie_probe.py

The second command needs OpenCV, Pillow and NumPy. It compares the darkest and brightest shapes of the subtitle to a template using normalized correlation, accounting for the horizontal crop. The timing of the first displayed frame can vary. Inspect any low score and use extra captures around a short response. For example, for cue 13 run python tools/movie_probe.py CH02/AN_03=13 in a fresh workspace after the main run and recheck. The 0.1.24 comparison also uses normal boot test95 frames 1, 3 and 5 and ending probe test98 frames 4, 8, 11 and 14. To reproduce test98, run python tools/save_probe.py /CH04/AN_16.SFD in a fresh workspace, then use the first ten lines of tools/movie-route.txt, advance 2970 and capture, advance 60 and capture 19 times, advance 430 and capture.

For the VMU run, use the route through the name grid, enter six As, choose Start, Left and A. Continue to the first choice with tools/movie-route.txt through save 1. In the probe this will be the save question. Press A seven times about 190 frames apart to save and overwrite. On the standard GDI start fresh with only the resulting A1 VMU seeded. Use tools/continue.txt and six more A presses about 220 frames apart. Avoid reusing a diagnostic save as a player save.

## Moving labels and campaign saves in 0.1.26

After editing navigation keyframes, regenerate the frame ranges and retune only the affected movies. Regenerate the interface manifest if a map command changes. Run the normal build checks from the project root.

    python tools/navigation.py
    python tools/tune.py AN_07 AN_11B AN_11C
    python tools/interface.py --write
    python tools/resident.py --write
    python tools/status.py --write
    python tools/build.py --write
    python tools/test_build.py
    python tools/compare_patches.py 0.1.25 0.1.26

The comparison decodes both patches against the same Japanese disc. Temporary file names in delta headers can differ even if reconstructed contents are identical. Expect only CH04/AN_11C.SFD to differ between these two versions.

To sample the fleet zoom and both orbital charts in a fresh test directory, run the following command once per build. Check the PNG files in work/maps-0.1.26 under each movie name. The diagnostic GDI stays outside work/output.

    python -u tools/movie_probe.py CH04/AN_07=map CH04/AN_11B=map CH04/AN_11C=map

For a standard campaign save, use the last command on the Earth map and save to a private A1 VMU. Test101 created this VMU through normal gameplay on 0.1.24. Start from a cold boot with the VMU alone. The following PowerShell route loads it and reopens the save menu. Use an unused output directory on repeat runs.

    Get-Content tools/continue.txt,tools/map-save.txt | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.26.gdi --root work/flycast --out work/test105 --seed work/test101/profile/data/T27901M_vmu_save_A1.bin --timeout 900

## 0.1.27 regression checks

For the current disc, use the same commands with 0.1.27 in place of 0.1.26, using the previous DCP as the first argument for the comparison. A normal Earth VMU from test106 was loaded into test112. On the map with Move highlighted, press Down twice and confirm to open Info. Up from List selects Analyze. For the equipment screen, use Down from Move, confirm, Down to Equip and confirm. After Uribatake finishes speaking, choose Equip Weapons and the first pilot.

    python tools/compare_patches.py 0.1.26 0.1.27
    Get-Content tools/movie-route.txt,tools/auto.txt | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.27.gdi --root work/flycast --out work/test108 --timeout 1200
    python tools/check_vwf.py work/test108 20

Check frame 41 first. If it already shows the Impact Laser attack panel, the Captain Mode screenshots are absent. In that case use the alternate measurements below. This checks a full line of Ruri dialogue in frame 40 and three labels from the combat panel in frame 41. Both modes compare against the packed font and use the same tolerance.

    python tools/check_vwf.py work/test108 20 --attack

## Earth campaign in 0.1.28

Run the following from PowerShell with an unused output folder. These cold boots seed a private VMU only. The first starts from Earth before the initial move. The second starts from the Point 816 objective after Nagumo's broadcast. The Flycast launcher sets up muted isolated profiles.

    python tools/earth.py | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.28.gdi --root work/flycast --out work/test125 --seed work/test106/profile/data/T27901M_vmu_save_A1.bin --timeout 1400
    python tools/earth.py --signal | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.28.gdi --root work/flycast --out work/test126 --seed work/test119/profile/data/T27901M_vmu_save_A1.bin --timeout 1400

The scripts send controller input without reading the current scene. Battles differ between runs. On test125 the profile appeared at frame-0078. On test126 the second encounter lasted beyond the last input. Test127 continued from slot 6 with 108 A presses of five frames each at 53-frame intervals after release, then waited 180 frames. Test128 resumed its slot 7 with Move already selected and moved two squares Up, adjacent to the Tulip. Selecting the occupied square itself leaves the cursor on the map. Press A, advance 510 frames, then send 144 A presses with the same delay and advance 210. Test128 saved slot 6 here at the plan confirmation menu, then accepted the plan and continued for another 144 presses.

For optional branches load test128 slot 6 within 0.1.28. Test129 selected Down and A to replay Hikaru's briefing. Test130 selected Up and A to see the three plan authors. The 0.1.28 runs only load states from the same build in these branches.

## Repair regression in 0.1.29

Start a normal cold boot using the private test132 save with the Nadesico-B at 50/150 HP. The route selects Service, Repair and the damaged hull. Use a new output folder for each run.

    python tools/earth.py --repair | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.29.gdi --root work/flycast --out work/test136 --seed work/test132/profile/data/T27901M_vmu_save_A1.bin --timeout 1400
    python tools/check_repair.py work/test136/frame-0013.png

The comparison reads the packed BB panel from the current English data track. It measures the cyan label up to the duration sprite and compares the last six columns of ink with the native capture. Use a full 640 by 480 screenshot of the repair page before confirmation. On 0.1.28 test135 frame 4, the texture ended at column 479 and the capture ended at 475. That pair failed the check. The packed texture tests cover both ship classes, including BC even when a matching VMU is unavailable.

## Optional leave event 126

In the post-Tulip Earth save from test132, return from Service to the strategic menu, choose Rest, then Yes. After breakfast advance to the portrait selector. Ruri, Hari and Prospector each offer different lines. Back returns to the command menu. Use Call and then Move. Select Crew Quarters, then Hikaru's room. Advance until the room list reappears. Select Saburota's room, then Talk. Finish his answer before using Move and choosing Back from the room list. Select Engine Room and Talk to Hikaru.

The script sets flag 82 at offset 0x1198 and 83 at 0x1242 within block 126. The condition at 0x08AE checks both. An early visit to the engine room only triggers 126-0866. Test151 reproduced that response. Test155 reached 126-087F by visiting the two rooms in order. Test156 advanced through the hangar and infirmary scenes.

## 0.1.30 component reports

Use fresh output directories for the two ordinary VMU boots. The first save starts after the Tulip battle and the second after another encounter on Earth. Repairs and optional scenes depend on play history.

    python tools/earth.py --leave | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.30.gdi --root work/flycast --out work/test161 --seed work/test132/profile/data/T27901M_vmu_save_A1.bin --timeout 1400
    python tools/earth.py --repair | python -B -u "$HOME/.codex/skills/flycast-ai/scripts/play.py" work/output/English-0.1.30.gdi --root work/flycast --out work/test162 --seed work/test159/profile/data/T27901M_vmu_save_A1.bin --timeout 1400

For EX-08CFC8 load test161 slot 9 in the same build. Press A for five frames then advance 53 frames 24 times. Continue ten times at 175 frames after each press, then wait 380 frames. From here, 12 A presses with 195 frames after each gave the full report on press eight in test168.

For EX-08CF94 resume test162 slot 3. Press A then B, Up to Move, confirm and move four squares north. In test163 the enemy attacked after waiting on the map. From test163 slot 5, test165 used 48 A presses with 53 frames after each press and waited 270 frames to capture the complete report. Encounter outcomes can change. Check the printed component name and the last line before continuing.

The source part table has eight entries. Regenerate the resident pool after editing alerts.txt and run the complete rebuild and verification.

    python tools/resident.py --write
    python tools/status.py --write
    python tools/build.py --write
    python tools/test_build.py
    python tools/compare_patches.py 0.1.29 0.1.30
