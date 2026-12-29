# OpenCyberRange RangeBox — Browser-Based Kali Attack Desktop
# Architecture: KasmVNC (Xvnc + built-in web server) + XFCE4
#
# Build:
#   docker build -t opencyberrange/rangebox:lite --target lite RangeBox/
#   docker build -t opencyberrange/rangebox:full RangeBox/
#
# Run (standalone test):
#   docker run --rm -p 6080:6080 --shm-size=256m opencyberrange/rangebox:lite
#   Open http://localhost:6080/vnc.html

FROM kalilinux/kali-rolling@sha256:6ec743d9fc5cd397451eeddeff3869bcfab5de9bd5dec5b1f34cbfbd80313073 AS lite

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=UTC \
    LANG=en_US.UTF-8 \
    MOZ_DISABLE_CONTENT_SANDBOX=1

# ── Layer 1: Desktop environment + VNC stack ────────────────────────────
ARG KASMVNC_VERSION=1.5.2
ARG KASMVNC_SHA256=f57bba80fe7f0ca95e598c395a6a5292d16e04be1e09949410415492ead62fba

RUN apt-get update && apt-get install -y --no-install-recommends \
    x11-utils \
    xfce4 \
    xfce4-terminal \
    dbus-x11 \
    ssl-cert \
    fonts-liberation \
    fonts-dejavu-core \
    supervisor \
    sudo \
    locales \
    curl \
    ca-certificates \
    && curl -fsSL --retry 3 -o /tmp/kasmvnc.deb \
        "https://github.com/kasmtech/KasmVNC/releases/download/v${KASMVNC_VERSION}/kasmvncserver_kali_kali-rolling_${KASMVNC_VERSION}_amd64.deb" \
    && echo "${KASMVNC_SHA256}  /tmp/kasmvnc.deb" | sha256sum -c - \
    && apt-get install -y --no-install-recommends /tmp/kasmvnc.deb \
    && make-ssl-cert generate-default-snakeoil --force-overwrite \
    && rm -f /tmp/kasmvnc.deb \
    && sed -i 's/# en_US.UTF-8/en_US.UTF-8/' /etc/locale.gen && locale-gen \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# ── Layer 2: Core pentesting tools ─────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Reconnaissance & enumeration
    nmap masscan gobuster dirb nikto whatweb \
    enum4linux smbclient smbmap dnsrecon \
    # Active Directory & Windows
    netexec evil-winrm \
    # Exploit database (searchsploit)
    exploitdb \
    # Exploitation
    sqlmap \
    # Remote access
    freerdp-x11 \
    # Password attacks
    hydra medusa john hashcat \
    # Web & networking
    curl wget \
    netcat-openbsd ncat socat tcpdump \
    net-tools iputils-ping dnsutils traceroute iproute2 \
    # Packet analysis
    tshark wireshark \
    # Database clients
    default-mysql-client \
    # SNMP
    snmp onesixtyone \
    # Forensics & analysis
    binwalk foremost libimage-exiftool-perl sleuthkit \
    # OT/ICS Modbus client used by the OT track
    mbpoll \
    # Java runtime for Karate and Ghidra-based labs
    default-jre-headless \
    # Malware triage and image metadata used by declared lab tools
    clamav exiv2 \
    # Static reversing (S7comm Python client comes from pip below; Kali
    # dropped the python3-snap7 apt package in the rolling repository)
    ghidra \
    # OSINT, image analysis & steganography
    steghide pngcheck imagemagick ruby ruby-dev zlib1g-dev python3-pil \
    # Network defense
    suricata \
    # Scripting & development
    python3 python3-pip python3-venv \
    git \
    # SSH utilities
    openssh-client sshpass ftp \
    # Editors & terminal tools
    vim nano tmux \
    # Utilities
    jq xxd file unzip \
    # Firewall (gateway blocking in entrypoint)
    iptables \
    # Local DNS for clean reverse lookups (PTR from /etc/hosts)
    dnsmasq \
    # Browser for web exploitation labs
    firefox-esr \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Backwards-compat alias: crackmapexec was renamed to netexec in Kali.
RUN if command -v nxc >/dev/null 2>&1 && [ ! -e /usr/bin/crackmapexec ]; then ln -s "$(command -v nxc)" /usr/bin/crackmapexec; fi

# ── Layer 3: Python tools ──────────────────────────────────────────────
RUN pip3 install --no-cache-dir --break-system-packages \
    impacket \
    volatility3 \
    oletools \
    python-snap7 \
    requests \
    beautifulsoup4 \
    && gem install --no-document zsteg \
    && ln -sf /usr/local/bin/vol /usr/local/bin/vol3 \
    && ln -sf /usr/bin/python3 /usr/local/bin/python \
    && ln -sf /usr/share/doc/python3-impacket/examples/mssqlclient.py /usr/local/bin/mssqlclient.py \
    && chmod +x /usr/share/doc/python3-impacket/examples/mssqlclient.py

# ── Layer 4: Wordlists ────────────────────────────────────────────────
# SecLists is MIT. Only the wordlists the exercises reference are baked in,
# at their documented paths. Pinned to a repository commit so two builds from
# the same inputs are equivalent.
ARG SECLISTS_COMMIT=a252ee440077942778d43b0a087ff01870900f23
RUN mkdir -p /usr/share/seclists/Discovery/Web-Content \
             /usr/share/seclists/Discovery/DNS \
             /usr/share/seclists/Passwords/Common-Credentials \
             /usr/share/wordlists/dirb \
             /usr/share/wordlists/dirbuster && \
    curl -sfL https://raw.githubusercontent.com/danielmiessler/SecLists/${SECLISTS_COMMIT}/Discovery/Web-Content/common.txt \
        -o /usr/share/seclists/Discovery/Web-Content/common.txt && \
    cp /usr/share/seclists/Discovery/Web-Content/common.txt /usr/share/wordlists/dirb/common.txt && \
    curl -sfL https://raw.githubusercontent.com/danielmiessler/SecLists/${SECLISTS_COMMIT}/Discovery/Web-Content/DirBuster-2007_directory-list-2.3-medium.txt \
        -o /usr/share/seclists/Discovery/Web-Content/directory-list-2.3-medium.txt && \
    ln -s /usr/share/seclists/Discovery/Web-Content/directory-list-2.3-medium.txt \
        /usr/share/wordlists/dirbuster/directory-list-2.3-medium.txt && \
    curl -sfL https://raw.githubusercontent.com/danielmiessler/SecLists/${SECLISTS_COMMIT}/Discovery/DNS/subdomains-top1million-5000.txt \
        -o /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt && \
    curl -sfL https://raw.githubusercontent.com/danielmiessler/SecLists/${SECLISTS_COMMIT}/Passwords/Common-Credentials/xato-net-10-million-passwords-100.txt \
        -o /usr/share/seclists/Passwords/Common-Credentials/xato-net-10-million-passwords-100.txt && \
    curl -sfL https://raw.githubusercontent.com/danielmiessler/SecLists/${SECLISTS_COMMIT}/Passwords/Common-Credentials/probable-v2_top-1575.txt \
        -o /usr/share/seclists/Passwords/Common-Credentials/probable-v2_top-1575.txt

# ── Layer 5: System configuration ─────────────────────────────────────

# Create non-root user with passwordless sudo and passwordless su to root
RUN useradd -m -s /bin/bash -G sudo,ssl-cert kali && \
    echo "kali ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers && \
    echo "kali:kali" | chpasswd && \
    passwd -d root

# Supervisor config (alternative process manager)
COPY supervisord.conf /etc/supervisor/conf.d/rangebox.conf

# Entrypoint script
COPY entrypoint.sh /entrypoint.sh
# Normalize CRLF from Windows checkouts; a CR in the shebang makes the
# container fail with "exec /entrypoint.sh: no such file or directory".
RUN sed -i 's/\r$//' /entrypoint.sh && chmod 755 /entrypoint.sh

# XFCE preferred applications — ensure terminal icon opens the terminal, not the browser
RUN mkdir -p /home/kali/.config/xfce4 && \
    echo "TerminalEmulator=xfce4-terminal" > /home/kali/.config/xfce4/helpers.rc && \
    echo "WebBrowser=firefox-esr"        >> /home/kali/.config/xfce4/helpers.rc && \
    echo "FileManager=thunar"            >> /home/kali/.config/xfce4/helpers.rc

# Pasting a command from the workbook is the normal workflow. xfce4-terminal's
# unsafe-paste dialog interrupts every multi-line command, so disable it
# system-wide; the clipboard is already bridged and reviewed by the platform.
RUN mkdir -p /etc/xdg/xfce4/terminal && \
    printf '[Configuration]\nMiscShowUnsafePasteDialog=FALSE\n' \
      > /etc/xdg/xfce4/terminal/terminalrc

# OCR desktop wallpaper
COPY ocr-wallpaper.png /usr/share/backgrounds/ocr-wallpaper.png
# xfdesktop falls back to the desktop-base default when the per-monitor
# property has not been created yet. Point that fallback at the branded
# wallpaper so KasmVNC sessions do not start on a black root window.
RUN mkdir -p /usr/share/images/desktop-base && \
    cp /usr/share/backgrounds/ocr-wallpaper.png /usr/share/images/desktop-base/default
RUN mkdir -p /home/kali/.config/xfce4/xfconf/xfce-perchannel-xml && \
    cat > /home/kali/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml << 'XFCEXML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
      <property name="monitorscreen" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/ocr-wallpaper.png"/>
          <property name="image-style" type="int" value="5"/>
          <property name="color-style" type="int" value="0"/>
          <property name="rgba1" type="array">
            <value type="double" value="0.0"/>
            <value type="double" value="0.0"/>
            <value type="double" value="0.0"/>
            <value type="double" value="1.0"/>
          </property>
        </property>
      </property>
      <property name="monitor0" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/ocr-wallpaper.png"/>
          <property name="image-style" type="int" value="5"/>
          <property name="color-style" type="int" value="0"/>
          <property name="rgba1" type="array">
            <value type="double" value="0.0"/>
            <value type="double" value="0.0"/>
            <value type="double" value="0.0"/>
            <value type="double" value="1.0"/>
          </property>
        </property>
      </property>
    </property>
  </property>
</channel>
XFCEXML

# Standard XDG desktop folders + Thunar icon view
RUN mkdir -p /home/kali/Desktop /home/kali/Documents /home/kali/Downloads \
             /home/kali/Music /home/kali/Pictures /home/kali/Public \
             /home/kali/Templates /home/kali/Videos /home/kali/Scripts && \
    mkdir -p /home/kali/.config && \
    cat > /home/kali/.config/user-dirs.dirs << 'XDGDIRS'
XDG_DESKTOP_DIR="$HOME/Desktop"
XDG_DOWNLOAD_DIR="$HOME/Downloads"
XDG_TEMPLATES_DIR="$HOME/Templates"
XDG_PUBLICSHARE_DIR="$HOME/Public"
XDG_DOCUMENTS_DIR="$HOME/Documents"
XDG_MUSIC_DIR="$HOME/Music"
XDG_PICTURES_DIR="$HOME/Pictures"
XDG_VIDEOS_DIR="$HOME/Videos"
XDGDIRS

RUN mkdir -p /home/kali/.config/Thunar && \
    cat > /home/kali/.config/Thunar/thunarrc << 'THUNARRC'
[Configuration]
LastView=ThunarIconView
DefaultView=ThunarIconView
LastIconViewZoomLevel=THUNAR_ZOOM_LEVEL_100_PERCENT
THUNARRC

# Fix zsh prompt: replace Korean ㉿ glyph with plain @ (font doesn't include it)
RUN sed -i "s/prompt_symbol=㉿/prompt_symbol='@'/" /home/kali/.zshrc

# Login banner: warn that external internet is not available
RUN { echo ''; \
      echo '# ── RangeBox login banner ──'; \
      echo 'if [ ! -f /tmp/.rangebox_banner_seen ]; then'; \
      echo '  touch /tmp/.rangebox_banner_seen'; \
      echo '  echo "RangeBox ready. External internet is disabled. Type clear to reset the screen."'; \
      echo 'fi'; \
    } | tee -a /home/kali/.bashrc >> /home/kali/.zshrc

# clear(1) that also drops the scrollback buffer. Stock ncurses clear emits
# only ED2, so the previous screen survives a scroll up and xfce4-terminal
# keeps that history. This wrapper adds ED3 (erase saved lines) and installs
# in /usr/local/bin so it wins on PATH for bash and zsh without aliases.
RUN printf '#!/bin/sh\nprintf "\\033[H\\033[2J\\033[3J"\n' \
      > /usr/local/bin/clear && chmod 0755 /usr/local/bin/clear

# Firefox profile seed. Firefox reads user.js and chrome/userChrome.css from an
# existing profile, and its profile database records the install hash of the
# build path. Run it once here so the database is generated with the correct
# hash, then add the OCR defaults to the profile it selected. The stylesheet
# hides the "security sandbox is disabled" infobar; SECURITY-MODEL.md explains
# why that is a documented trade-off rather than a bug.
COPY firefox/user.js /tmp/ocr-user.js
COPY firefox/chrome/userChrome.css /tmp/ocr-userChrome.css
RUN export HOME=/home/kali; \
    runuser -u kali -- env HOME=/home/kali timeout 90 firefox-esr --headless --new-instance \
        --screenshot /tmp/ocr-firstrun.png "data:text/html,rangebox" \
        >/tmp/ocr-firstrun.log 2>&1 || true; \
    base=/home/kali/.config/mozilla/firefox; \
    [ -f "$base/profiles.ini" ] || base=/home/kali/.mozilla/firefox; \
    profile=$(awk -F= '/^\[Install/{i=1} i && $1=="Default"{print $2; exit}' "$base/profiles.ini"); \
    [ -n "$profile" ] || profile=$(awk -F= '/^\[Profile0\]/{p=1} p && $1=="Path"{print $2; exit}' "$base/profiles.ini"); \
    test -n "$profile"; \
    mkdir -p "$base/$profile/chrome"; \
    cp /tmp/ocr-user.js "$base/$profile/user.js"; \
    cp /tmp/ocr-userChrome.css "$base/$profile/chrome/userChrome.css"

# Set ownership
RUN chown -R kali:kali /home/kali

EXPOSE 6080

HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
    CMD curl -sf http://localhost:6080/vnc.html || exit 1

USER kali
WORKDIR /home/kali

ENTRYPOINT ["/entrypoint.sh"]

# ── Full image: adds Metasploit ────────────────────────────────────────
FROM lite AS full

USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    metasploit-framework \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

USER kali
WORKDIR /home/kali
ENTRYPOINT ["/entrypoint.sh"]
