# Launcher icons for the published shells

One folder per APK on release `v1.0`, with the five density buckets Android
expects: mdpi 48, hdpi 72, xhdpi 96, xxhdpi 144, xxxhdpi 192.

These are the same images the build generates: the shells under `app/src/<flavour>/res`
get theirs from `tools/make-icons.py` at build time, and `focusdesk` keeps its
own copy in its own project. This folder keeps the finished PNGs in one place
so they can be reviewed, reused or handed to a designer without building anything.
