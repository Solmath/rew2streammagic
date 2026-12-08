# rew2streammagic

rew2streammagic is a Python tool to parse Room EQ Wizard (REW) equalizer description files (Equalizer APO file format) and apply the extracted equalizer settings to Cambridge Audio StreamMagic devices.

## Features

- Parse REW filter files with up to seven active equalizer bands
- Supports various filter types (PEAKING, LOWSHELF, HIGHSHELF, LOWPASS, HIGHPASS)
- Maps REW filter types to StreamMagic-compatible types
- Communicates with StreamMagic devices to set user EQ parameters

## Usage

Requires Python 3.11 or newer. Install the latest release from PyPI with `uv`
(recommended):

```bash
uv tool install rew2streammagic
```

Alternatively, install with `pipx`:

```bash
pipx install rew2streammagic
```

Or install into your active Python environment with `pip`:

```bash
python -m pip install rew2streammagic
```

Prepare a REW filter file and run:

```bash
rew2streammagic <path_to_eq_file>
```

Active filters must use band numbers 1 through 7 and gains from -6 to +3 dB
inclusive. Files exceeding these limits are rejected rather than changed.

To reset the EQ to the default values (taken from a CXN 100), download the
[default EQ file](https://raw.githubusercontent.com/Solmath/rew2streammagic/refs/heads/main/example_data/default.txt)
and use it as the input file.

Use `--host` to specify the device's IP address:

```bash
rew2streammagic <path_to_eq_file> --host 192.168.1.50
```

Use `--dry-run` to check parsing without connecting to the device, or `--timeout`
to set the connection timeout in seconds:

```bash
rew2streammagic <path_to_eq_file> --dry-run
rew2streammagic <path_to_eq_file> --timeout 10
```

The tool sends the EQ settings to your StreamMagic device if supported by its API
version. The host IP address is validated before connecting.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, running the
project locally, sample files, and tests.
