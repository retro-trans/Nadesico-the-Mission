# Changelog

## 0.1.0 - 2026-12-29
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Fetched from romsfun (7z): Kidou Senkan Nadesico - Nadesico the Mission (Japan), Dreamcast GD-ROM.
- Disc identity from IP.BIN: GD-ROM1/1, product T27901M, version V1.003, date 19990717, boot 1ST_READ.BIN, title NADESICO THE MISSION (SEGA LC-T-279).
- Contents: 3-track BIN/CUE set (Track 3 data, 1,185,760,800 bytes; tracks 1-2 audio/session), 1,191,142,626 bytes total.
- Track 1 hashes: MD5 c027e61c76353ad78681b9fcc245b81c / SHA1 fdd2fc04ca4ad9a25fc06f68599f951b3039c878 / CRC32 97e4bf6e.
- Archive kept as work/output/...(Redump).7z.


## 0.1.1 - 2026-12-29
- Added the GD-ROM reader, script and executable inventories, source fingerprints, English exporter, SH-4 disassembly helper, proportional font patch and local GDI/DCP builder.
- Translated the opening, first 80 tutorial entries, and recurring speaker labels, choices and save prompts. See coverage.md for counts and open work.
- Fixed a crash when Prospector overran the 16-byte speaker buffer by relocating the current and previous names into separate 64-byte areas.
- Added silent headless opening and battle replay routes. The title, name keyboard and battle graphics remain in Japanese.

## 0.1.2 - 2026-12-29

- Expanded English script coverage to 4,935 of 11,699 physical non-ASCII entries. Blocks 001 through 013 have no pending static entries. Kept 121 runtime speaker fields across the disc.
- Translated first-battle outcomes, crew introductions, strategy and Link tutorials, Earth patrol events, the sortie briefing, shared battle events and recurring choices.
- Added 38 battle-help strings and 24 unit or terrain labels plus Omoikane's help label. Updated seven PVR textures including the title, options and battle panels.
- Added speaker and neighboring-scene matching, bounded text storage reuse, standalone tab preservation, and tests for damaged data, pointer bounds, source hashes, controls and layout.
- Verified fresh silent Flycast starts through both tutorial responses and into the first combat screen. Verified Move, Action and Info help and title options. Hardware, save/load and later routes remain untested.
- Kept the 0.1.1 DCP. No public release.

## 0.1.3 - 2026-12-29

- Added 348 entries to the English script, including the Aestivalis contest, the Cattleya rescue, salvage and the lunar approach. Blocks 001 to 022 now have all static entries inserted.
- Added 236 combat notifications and labels for damage, pilots, weapons, skills and targeting. A small SH-4 routine sets up 349 references to text loaded with NADE16.FON. See debug_tools.md for hardware risks.
- Added an Auto battle replay and two regression tests. All ten tests passed, including the DCP comparison against all twelve rebuilt resources.
- Archived the previous build as a DCP. No publication.

## 0.1.4 - 2026-12-29

- Added 1,268 script entries, bringing the total to 6,551. Translated the lunar dock, Aestivalis ground combat, Hisago Plan, Salvia rescue, Kotoshiro defense, atmospheric entry and initial Mars exploration through 042. Included repeated events on later routes.
- Corrected inline speaker detection and unified briefing, award and upgrade messages. Checked 170 Omoikane awards against 44 source item names including spelling variants and multi-item rewards.
- Added 132 executable entries, including inventory, repair, battery, damage, setup, barrier and Captain Mode text. The extended font carries 510 references to 368 strings.
- Added an executable coverage manifest, simultaneous width diagnostics and tests for speaker changes, award quantities and formatted item messages. All 13 tests passed. Verified local DCP against clean source resources. Kept the previous DCP and removed the superseded descriptor.
- No publication. Hardware and full playthrough testing remain open.

## 0.1.5 - 2026-12-29

- Localized 51 more tile placements in 18 battle textures including the repair diagram, system labels, warnings and mission banners. Added ARGB4444 caption support. Added 48 executable records including VMU messages, locations and confirmation dialogs.
- Replaced substring searches in disc readback with ISO directory parsing so BC.PVR and BBC.PVR resolve separately. Added tests for every root filename and all tile regions. All 15 tests passed.
- Verified repair selection and confirmation and Continue with an empty card. The highlighted Yes has partial letter overlap. Port and slot graphics are still Japanese. Prior DCPs remain local.

## 0.1.6 - 2026-12-29

- Added upper and lower case English name entry, digits and punctuation with the original six-character limit. Updated registration, confirmation and emergency graphics, VMU port and slot labels and the space warning.
- Fixed the overlapping highlights on Yes and No with two fixed cells per reply. Restored the dark keyboard backdrop after the first preview revealed the background through the keys.
- Added chapter subdirectory support to the builder and patch comparison. All 16 tests passed, including the key map and comparison of 36 decoded files against the GDI.
- The final cold boot accepted six W characters. Separate runs checked the empty card and the repair dialog. Compatibility with original names, saving progress and real hardware still need tests. No release.

## 0.1.7 - 2026-12-29

- Added 826 script entries including all outstanding static entries in 043 through 060. Covered the Mars facility, canyon escorts, polar battle, Jupiter orders and asteroid rescues.
- Updated the ship, colony and equipment glossary and corrected the Roller Dash graphic.
- Built the local GDI and DCP. All 16 tests passed. A muted Flycast cold boot reached registration, combat, repair confirmation and the undamaged ship response. Later branches and hardware remain untested. No release.

## 0.1.8 - 2026-12-29

- Added 720 script entries through block 082, including the Jupiter missions, pilot competitions, the Fifth Fleet confrontation and both crew selections.
- Added a packed glyph test and a Flycast screenshot width check for 16 and 24 pixel text. Corrected literal opening brace encoding. Expanded the disc check to all 36 resources and the DCP file list.
- All 17 tests passed. Verified the English Captain Mode choice, options, field message and attack forecast in muted Flycast. New story scenes await playtesting. Local build only.

## 0.1.9 - 2026-12-29

- Added 1,790 script entries through 125. Covered both crew routes at Mars, Ruri's rescue, the battles with Nagumo and Sharon, and command training evaluations.
- Corrected repeated lines referring to different pilots. Added a regression test and support for seven secondary stage label references in the script tools.
- All 19 tests passed. Verified all 36 DCP resources and the English attack forecast in muted Flycast. Late routes still require playtesting. No release.

## 0.1.10 - 2026-12-29

- Finished static NADESICO.DAT coverage across 146 blocks. Added shipboard visits, alternate missions, training, upgrades, skill prompts and debug text.
- All 21 tests passed. The Flycast opening combat route passed VWF checks. Later scenes require runtime testing. No release.

## 0.1.11 - 2026-12-31

- Added 110 English lines for 43 weapon and pilot skill panels. Corrected the dialogue variant count in coverage.
- Verified the local disc and patch, 22 tests and three opening combat width checks. No release.

## 0.1.12 - 2026-12-31

- Added 550 resident translations and two VMU descriptions. Covered crew names, combat lines, retreat, repairs, leave, equipment and unit help.
- Added tests for internal aliases, VMU labels and 105 panel slots. All 23 tests passed and muted Flycast passed three VWF checks.
- Added texture and silent movie preview inventories. Credits and additional artwork still require work. Local build only.

## 0.1.13 - 2026-12-31

- Added unit title cards, link and skill banners, results and attack panels, the end message and the empty weapon tile inside WEAPON.CAT. Fixed Ram in the Tulip hint and failure message.
- Verified the patch, 23 tests, the unchanged remainder of WEAPON.CAT and three Flycast width samples. No release.

## 0.1.14 - 2026-12-31

- Added 96 texture replacements for crew navigation, growth settings, equipment, assessments and chapter event cards. Matched Aim and Reflex on crystals.
- Verified local DCP, disc, 23 tests and three Flycast VWF samples. No release.

## 0.1.15 - 2026-12-31

- Added English location captions to PE01, PE03 and PE05, a packet preservation test and a new cold boot replay with 20 extra opening captures.
- All 24 tests passed. Verified PE01 and three VWF samples in Flycast. There is a black-level change while captions are shown. No release.

## 0.1.16 - 2026-12-31

- Added English scrolling credits, retaining original personal name images beside the English readings. Several readings are tentative. Corrected brightness changes outside movie captions.
- Verified all 24 tests, including 7,350 credit frames. Muted Flycast showed the first location caption and passed three VWF checks. No release.

## 0.1.17 - 2026-12-31

- Added English text to nine anime sequences and 49 additional textures, including Uribatake's lectures, the Hisago maps and three background signs.
- Added per-picture encoding profiles, cached video verification and a longer battle replay. Verified patch reconstruction and disc readback. See coverage.md for remaining Japanese details and provisional readings. Local build only.

## 0.1.18 - 2026-12-31

- Translated seven battle map textures with planet, satellite, colony, wreckage, orbit and defense line labels. Added map reconstruction and regression tests. Confirmed Earth and the split ship panel in muted Flycast.
- All 25 tests passed. Retained the latest playable disc and ten DCPs. No release.

## 0.1.19 - 2026-12-31

- Shortened the proficiency tally suffix to fit the original 16-byte work area. This prevents a leftover panel from obscuring the mission results and later dialogue. Added a regression test and extended the replay through the results screen.
- Verified 26 tests and a muted Flycast cold boot with three variable-width font checks. No release.

## 0.1.20 - 2026-12-31

- Translated opening combat warnings and the ramen cart in AN_12. Added a denser scene review option to tools/audit.py and aspect correction for 320 by 480 movie lettering.
- Verified all 26 tests against the staged disc and DCP. Local build only.

## 0.1.21 - 2026-12-31

- Corrected opening caption margins after checking the display crop. Added one more cockpit warning.
- Classified ten apparent string pointers as SH-4 code after checking their instruction sequences. Left their bytes untouched. No release.
- All 26 tests passed. The muted opening displayed both adjusted captions and continued to the title.
- Confirmed both font sizes against three in-game samples on a second cold boot.

## 0.1.22 - 2026-12-31

- Reviewed 655 additional movie samples. Added English unlock and approval messages, break notices, an intercept order and the Omoikane label in AN_10.
- Corrected the flying report titles in AN_13, including the Seiyu shopping joke and the first-half reporting period. Kept the original charts and animated pages.
- Local build only.
- Passed all 26 tests and three VWF comparisons in muted test90. Movie dialogue subtitles are pending.

## 0.1.23 - 2026-12-31

- Added 203 timed English dialogue and narration cues across 17 movies. Reviewed alternate endings separately. Original sound packets stay in place.
- Added local speech timing tools, checked subtitle placement against existing labels, and added decoded contrast checks at the beginning, middle and end of each line.
- Preserved the two compact black B pictures before the ghost story conversation. Local testing only.

- Passed 27 tests, including the decoded contrast checks for 264 lines. A diagnostic VMU write and overwrite worked. The standard disc read the VMU after a cold boot. The rank overlapped the player name.

## 0.1.24 - 2026-12-31

- Changed the VMU slot prefix to Capt. on both Save and Load. Added a check against the 40-pixel space between the two draw calls. No release.
- Verified the six-letter slot on the diagnostic save and on a cold load of the standard GDI. All 27 tests passed, including the movie and patch checks. Test95 matched all three VWF samples.
- Confirmed every authored speech cue in a Flycast capture. Played the entire credits movie through a diagnostic alias. Inspected the last publisher and distribution rows and verified playback returned to dialogue.
- Used the standard Earth map command in tests 100 and 101 to save. Test102 resumed that campaign on a cold boot with only the VMU. The command labeled Log opened Save.

## 0.1.25 - 2026-12-31

- Renamed Log to Save on the strategic map after verifying the actual command. Updated all three visual states.
- Replaced the two fixed orbital legends with moving English labels in both ending variants. Replaced the static fleet list with ten tracked ship names and shifted the spoken line below the zoom. Tsukiwa is a provisional reading.
- Added checks on the decoded lettering across the tracking intervals. Local testing only.
- All 27 tests passed. Visual inspection found two pans in AN_11C that advance a frame ahead of the common chart timeline.

## 0.1.26 - 2026-12-31

- Corrected AN_11C frames 750 through 759 and 800 through 809. Added a check for uncovered bright cyan letters in both source pans alongside the checks on decoded English text. Local build only.
- All 27 tests passed. Only CH04/AN_11C.SFD differed after decoding both patches. Verified a normal Earth VMU save, overwrite and cold reload. Flycast cropped the last letter of Fukemachizuki during the fleet zoom.

## 0.1.27 - 2026-12-31

- Corrected the fleet marker to Tinaria after checking multiple frames. Added nine missing fleet terms to the glossary. Inset the long ship name and the planetary labels at the screen edges. Added a check for a ten-pixel horizontal margin around visible lettering in the three tracked sequences.
- All 27 tests passed. Reconstructed 280 files per patch and confirmed the three movie changes. Checked both charts and the full final fleet label in Flycast. Test108 matched all three predicted VWF endpoints. Tests 112 through 116 covered the Earth VMU, Analyze, pilot selection and equipment. Local only.
- Tests 117 through 122 cleared the first Earth battle, played Nagumo's broadcast in context, saved on the next map, resumed on a cold boot and earned Weapon Parts. The rank on Nagumo's profile disagreed with his original profile and dialogue.

## 0.1.28 - 2026-12-31

- Corrected Nagumo's Joint Forces rank on CH01/EDW04 from Lt. to Cdr. Added a check against dialogue 007-053C and glossary terms for Commander and Earth Alliance. Local testing only.
- All 28 tests passed. Only CH01/EDW04.PVR changed in the reconstructed patch. Verified the corrected profile through normal Earth gameplay. Reached the Tulip briefing, exercised all three menu choices, cleared the battle and reloaded a post-battle VMU. Found the duration sprite covers part of Repair Time.

## 0.1.29 - 2026-12-31

- Reserved the right nine pixels of the Repair Time label for overlap and spacing on BB and BC. Checked that the packed glyphs and shadow stay within the visible width. Local testing only.
- All 28 tests passed. Both duration states showed the complete final letter on Nadesico-B. Compared the full DCP contents against 0.1.28 and confirmed changes only in BB.PVR and BC.PVR. The opening VWF measurements matched the simulated endpoints. Verified the optional leave event through its return to the Earth map.

## 0.1.30 - 2026-12-31

- Revised Uribatake's two repair reports so they read naturally with HP and equipment names. Check the eight entries in the original part table and reserve room for the longest actual substitution. Added a test for all 16 message and component combinations. The resident pool grows by 16 bytes. Local testing only.
- The prior 29 tests passed. The new playtest also confirmed loss and recovery on Earth.

## 0.1.31 - 2026-12-31

- Removed the misleading count from Omoikane's growth tutorial. The screen allows Balanced as well as Melee and Ranged. Matched Ruri's missile example to Projectile on the proficiency screen.
- Checked the original meanings, edited for the two speakers and proofread the line breaks. Added a tutorial regression test. All 30 tests passed. Compared 280 decoded files to 0.1.30. Only NADE16.FON and NADESICO.DAT changed.
- Verified the growth message, selection and battle return, Tulip victory, rewards and VMU reload in muted Flycast. Local only. The local playtest report is in `work/playtests/Nadesico-20261231-1320/report.md`.


### Repository setup, 2026-12-31

- Added the contributor guide, licenses and private repository setup for pow. Added English-only export and restore commands for the working inputs. Local game build remains 0.1.31.
- Kept original discs, local builds, screenshots, working scripts and saves out of Git.
- Verified that a clean checkout restored all 194 English inputs and reproduced the 0.1.31 data track byte for byte. Documented the local path metadata in DCP delta headers.

## 0.8.0 - 2026-12-31

- First public English patch for the Japanese Dreamcast disc T27901M V1.003. Use the original CUE and three BIN tracks. The English game files match 0.1.31.
- Added the full DCP route for Retro Trans Automatic and registered the Dreamcast product ID. Removed machine-specific filenames from all 280 delta headers. Fixed ZIP timestamps for local builds.
- No earlier public patch or upgrade is required. Back up your VMU before starting a new build.
