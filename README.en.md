[🇧🇷 Português](README.md) · 🇺🇸 English

# Pomar Wallpaper

The Mac-style wallpaper settings: dynamic wallpapers that follow the sun, automatic light and dark, solid colors, your photos, auto-change and the same picture on the lock screen.

Part of **[Pomar OS](https://github.com/Pomar-OS/pomar-os)**, which brings the Mac way of working to any computer running Ubuntu 24.04, especially old Macs. Development happens in `pomar-os`; this repository is a copy synced on every release, for anyone who wants to study or reuse just this program. The interface is in Brazilian Portuguese (in Pomar OS this app is called **Plano de Fundo**).

![Wallpaper](https://raw.githubusercontent.com/Pomar-OS/pomar-os/main/docs/imagens/plano-de-fundo.webp)

## What it does

- A preview of the desktop at the top and thumbnail sections: Dynamic, Landscapes, Earth, Abstract, Colors and your photo folders
- Appearance per wallpaper: Automatic (follows Dark Mode), Dynamic (changes through the day), Light or Dark
- Dynamic wallpapers follow the sun position, computed on the computer itself (no internet), for the Weather city or the time zone
- Solid colors and "Custom Color…"; Add Folder… shows your photos as thumbnails
- Change picture: at login, on wake, every 5 seconds up to every day, in order or shuffled
- Photo fit: Fill Screen, Fit to Screen, Stretch, Center or Tile, with the side color
- The lock screen uses the same wallpaper; multiple displays: one picture for all or one per display
- Mac-like shortcuts: desktop right-click ▸ Change Wallpaper…, Celeiro ▸ Services ▸ Set Desktop Picture and Photos ▸ Use as Wallpaper
- A lightweight user service (systemd): it sleeps until the next change; also from the command line, macbook-fundo

## Use

The easiest way is to install the whole of Pomar OS: see the [install guide](https://github.com/Pomar-OS/pomar-os/blob/main/docs/INSTALL.en.md).

To study or run just this program on Ubuntu 24.04 with KDE Plasma 5, the code is in `src/` (with `src/comum/`, the library shared by the apps). Dependencies for each app are listed in step `75-macos.sh` of pomar-os.

The names shown on screen come from the brand package (`src/comum/marca.py`).

## Tests

The `teste_*.py` files run headless (`QT_QPA_PLATFORM=offscreen`) with fake data and services.

## License and authors

GPL-3.0. Created by **Alan Grossi** and **Claude** (Anthropic), 2026.

