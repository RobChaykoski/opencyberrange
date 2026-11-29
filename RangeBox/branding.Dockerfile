# Fast branded-wallpaper overlay for hosts that already have the RangeBox image.
#
# The canonical build is RangeBox/Dockerfile; this overlay only replaces the
# wallpaper and the desktop-base fallback so a host does not need to rebuild the
# Kali tool layer. Build with scripts/build-rangebox-branding.sh.
FROM opencyberrange/rangebox:lite
USER root
COPY ocr-wallpaper.png /usr/share/backgrounds/ocr-wallpaper.png
COPY ocr-wallpaper.png /usr/share/images/desktop-base/default
USER kali
