# armplay-cemu

ArmPlay's build of the [Cemu libretro core](https://github.com/WizzardSK/cemu-libretro) (Wii U, MPL-2.0) for Android arm64.

It is upstream's core with one addition: a **Stacked** screen layout (`armplay/apply_patch.py`). Cemu's own "Top Bottom"
squeezes the TV picture and the GamePad's into one TV-sized picture; Stacked hands over a picture twice as tall instead,
the TV picture at full size on top and the GamePad's at the same size under it, so both keep all their detail.

This repo holds only that change and the workflow that builds it (`.github/workflows/armplay.yml`): every Monday it takes
upstream's latest code, adds the change, builds the Android core and publishes it as the release **armplay-latest**
(the core, plus the changed source files), where ArmPlay downloads it from. It only rebuilds when upstream or the patch
changed. Run it by hand from the Actions tab (ArmPlay build > Run workflow).

Cemu is © the Cemu Project and contributors; the libretro port is by WizzardSK. Both under the Mozilla Public License 2.0.
