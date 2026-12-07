#!/usr/bin/env python3
"""ArmPlay's change to cemu-libretro: a "Stacked" screen layout.

Cemu's own "Top Bottom" squeezes the TV picture (top 70%) and the GamePad's (bottom 30%) into one TV-sized picture, both
stretched. "Stacked" hands over a picture twice as tall instead: the TV picture at its full size on top, the GamePad's at
the same size under it, so both keep all their detail at 1x. Everything else (touch, the cursor) follows from
LibretroDRC_ComputeViewport, like the other layouts.

Run from the repo's root. Safe to run twice (it checks before changing anything).
"""
import sys, re

def edit(path, old, new, count=1):
    s = open(path, encoding="utf-8").read()
    if new in s:
        return
    if s.count(old) != count:
        sys.exit(f"{path}: expected {count} of {old[:60]!r}, found {s.count(old)}")
    open(path, "w", encoding="utf-8").write(s.replace(old, new))

# the layout itself
edit("src/libretro/LibretroDRC.h",
     "\tPictureInPicture, // primary fullscreen, secondary as small corner overlay\n",
     "\tPictureInPicture, // primary fullscreen, secondary as small corner overlay\n"
     "\tStacked,          // primary on top, secondary under it, each the full output size (the output is twice as tall)\n")

cl = "src/libretro/CemuLibretro.cpp"
edit(cl, '\tif (libretro_drc_iequals(v, "Picture in Picture")) return LibretroScreenLayout::PictureInPicture;\n',
     '\tif (libretro_drc_iequals(v, "Picture in Picture")) return LibretroScreenLayout::PictureInPicture;\n'
     '\tif (libretro_drc_iequals(v, "Stacked")) return LibretroScreenLayout::Stacked;\n')
edit(cl, '\tcase LibretroScreenLayout::PictureInPicture: return "Picture in Picture";\n',
     '\tcase LibretroScreenLayout::PictureInPicture: return "Picture in Picture";\n'
     '\tcase LibretroScreenLayout::Stacked: return "Stacked";\n')
edit(cl, "\tcase LibretroScreenLayout::TopBottom:\n\tcase LibretroScreenLayout::PictureInPicture:\n\t\treturn true;\n",
     "\tcase LibretroScreenLayout::TopBottom:\n\tcase LibretroScreenLayout::PictureInPicture:\n\tcase LibretroScreenLayout::Stacked:\n\t\treturn true;\n")
edit(cl, "\tcase LibretroScreenLayout::TopBottom:\n\t\tif (isPrimary)\n",
     "\tcase LibretroScreenLayout::Stacked:\n"
     "\t\t// each screen the full width and half the (doubled) height: nothing squeezed\n"
     "\t\toutX = 0;\n"
     "\t\toutY = isPrimary ? 0 : dstHeight / 2;\n"
     "\t\toutWidth = dstWidth;\n"
     "\t\toutHeight = dstHeight / 2;\n"
     "\t\treturn;\n\n"
     "\tcase LibretroScreenLayout::TopBottom:\n\t\tif (isPrimary)\n")
edit(cl, "bool LibretroDRC_OutputFollowsScreen(bool padView)\n{",
     "bool LibretroDRC_Stacked()\n{\n\treturn g_libretroScreenLayout == LibretroScreenLayout::Stacked;\n}\n\n"
     "bool LibretroDRC_OutputFollowsScreen(bool padView)\n{")
edit("src/libretro/LibretroDRC.h",
     "bool LibretroDRC_OutputFollowsScreen(bool padView);\n",
     "bool LibretroDRC_OutputFollowsScreen(bool padView);\n\n"
     "// The Stacked layout: the output is the TV picture's size, twice as tall.\n"
     "bool LibretroDRC_Stacked();\n")

# the output: twice as tall with Stacked
vr = "src/Cafe/HW/Latte/Renderer/Vulkan/VulkanRenderer.cpp"
edit(vr, "\tconstexpr uint32 maxWidth = 1280 * 4, maxHeight = 720 * 4;\n",
     "\tconstexpr uint32 maxWidth = 1280 * 4, maxHeight = 720 * 4 * 2;          // (x2: the Stacked layout)\n")
edit(vr, "\tif (!padView && !LatteTexture_graphicPackSetsResolution())\n\t\tLibretroDRC_DefaultOutputSize(width, height);\n",
     "\tif (!padView && !LatteTexture_graphicPackSetsResolution())\n\t\tLibretroDRC_DefaultOutputSize(width, height);\n"
     "\tif (!padView && LibretroDRC_Stacked())\n\t\theight *= 2;          // the GamePad picture under the TV picture, at the same size\n")

# Stacked shows both screens at once, like Side by Side / Top Bottom / Picture in Picture: each scan-out goes to its own place,
# TV first then GamePad. (Left out of this list, the single-screen routing put the GamePad's picture in both places)
edit("src/Cafe/HW/Latte/Core/LatteRenderTarget.cpp",
     "\t\tg_libretroScreenLayout == LibretroScreenLayout::PictureInPicture;\n",
     "\t\tg_libretroScreenLayout == LibretroScreenLayout::PictureInPicture ||\n"
     "\t\tg_libretroScreenLayout == LibretroScreenLayout::Stacked;\n")

# the option's choices
opts = "src/libretro/libretro_core_options.h"
s = open(opts, encoding="utf-8").read()
if '{ "Stacked", NULL }' not in s:
    s = s.replace('\t\t\t{ "Picture in Picture", NULL },\n', '\t\t\t{ "Picture in Picture", NULL },\n\t\t\t{ "Stacked", NULL },\n')
    open(opts, "w", encoding="utf-8").write(s)
print("Stacked layout applied")
