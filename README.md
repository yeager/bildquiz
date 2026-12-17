# Picture Quiz

Interactive visual quiz app with ARASAAC pictograms designed for children with autism and special educational needs.

## Accessibility Features

- **Large Text**: Minimum 16px body text, 24px+ headers for easy reading
- **High Contrast**: Bold colors and thick borders for clarity  
- **Large Touch Targets**: 60px+ buttons for motor skill challenges
- **Positive Reinforcement**: Celebrations and encouragement
- **Clear Interface**: Simple, uncluttered design

## Installation

```bash
git clone https://github.com/yeager/bildquiz.git
cd bildquiz
pip install -e .
bildquiz
```

## License

GNU General Public License v3.0

Built with ❤️ for children with special educational needs.

## Desktop icon installation

The application ships its own scalable desktop icon. Its desktop launchers and matching icon names, including compatibility aliases,
are declared in the Python package metadata.
To install only these assets for an existing local installation:

```sh
PREFIX="$HOME/.local" sh scripts/install-desktop-assets.sh
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor"
update-desktop-database "$HOME/.local/share/applications"
```

Package builders can use `DESTDIR="$package_root" PREFIX=/usr` with the same
installer. No application binaries or user settings are changed by this script.

## Desktop package release

Run `python3 scripts/build-desktop-release.py --rpm` with gettext, dpkg, RPM and
desktop-file-utils installed. The builder validates launcher/icon pairs, creates
DEB and RPM packages, and writes source, build metadata and SHA-256 checksums.
The **Desktop package release** workflow builds the exact selected commit and
publishes a versioned GitHub release after package validation. Runtime dependencies
are declared in `desktop-release.json`; package installation does not run pip.
