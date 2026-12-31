# =============================================================================
# .devcontainer/Dockerfile
#
# Ubuntu 22.04 image with the complete toolchain required to build
# lvgl_micropython (MicroPython + LVGL + ESP-IDF 5.x) and to flash / talk to an
# ESP32-S3 (Waveshare ESP32-S3-Touch-LCD-7B) over USB serial.
# =============================================================================
FROM mcr.microsoft.com/devcontainers/base:jammy

# Never prompt during package installation.
ENV DEBIAN_FRONTEND=noninteractive

# -----------------------------------------------------------------------------
# 1) Build tools + ESP-IDF host dependencies.
#    The packages you listed are a subset of the ESP-IDF 5.x Ubuntu 22.04
#    prerequisite list; the remainder are added so idf.py / make.py configure
#    and compile cleanly (flex/bison/gperf for the ESP-IDF tools, ncurses for
#    menuconfig, libusb for flashing, etc.).
# -----------------------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
        git \
        wget \
        curl \
        unzip \
        ca-certificates \
        python3 \
        python3-pip \
        python3-venv \
        python3-dev \
        python3-setuptools \
        build-essential \
        cmake \
        ninja-build \
        pkg-config \
        libffi-dev \
        libssl-dev \
        libusb-1.0-0-dev \
        flex \
        bison \
        gperf \
        libncurses-dev \
        libtool \
        automake \
        autoconf \
        ccache \
        dfu-util \
    && rm -rf /var/lib/apt/lists/*

# -----------------------------------------------------------------------------
# 2) Python tooling for flashing and REPL access.
#      esptool  -> erase the flash and write the merged firmware .bin
#      mpremote -> upload files / soft reset / open a REPL over USB serial
# -----------------------------------------------------------------------------
RUN python3 -m pip install --no-cache-dir --upgrade pip setuptools wheel \
    && python3 -m pip install --no-cache-dir esptool mpremote

# -----------------------------------------------------------------------------
# 3) Serial-port access for the non-root "vscode" user used by the container.
#    Membership in the `dialout` group lets /dev/ttyACM0 (passed through with
#    runArgs in devcontainer.json) be opened without needing --privileged.
# -----------------------------------------------------------------------------
RUN usermod -aG dialout vscode

# Use bash for RUN/CMD shells.
SHELL ["/bin/bash", "-c"]
