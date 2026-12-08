# rew2streammagic

rew2streammagic is a Python tool to parse Room EQ Wizard (REW) equalizer description files (Equalizer APO file format) and apply the extracted equalizer settings to Cambridge Audio StreamMagic devices.

## Features

- Parse REW filter files with up to seven active equalizer bands
- Supports various filter types (PEAKING, LOWSHELF, HIGHSHELF, LOWPASS, HIGHPASS)
- Maps REW filter types to StreamMagic-compatible types
- Communicates with StreamMagic devices to set user EQ parameters

## Prerequisites

- Python >= 3.11
- uv

## Usage

1. Prepare a REW filter file (see `example_data/` for samples).
   Active filters must use band numbers 1 through 7 and gains from -6 to +3 dB
   inclusive. Files exceeding these limits are rejected rather than changed.
   The `peaking.txt` and `filter_types.txt` samples include out-of-range gains
   and need adjustment before they can be applied.

1. Install dependencies

    ```bash
    uv sync
    ```

1. Run the tool:

    ```bash
    uv run rew2streammagic <path_to_eq_file>
    ```

1. The tool will parse the file and send the EQ settings to your StreamMagic device at the specified host IP address, if it is supported by the API version.

## Advanced options

- IP adress of the host can be set with the ```--host``` argument

    ```bash
    uv run rew2streammagic <path_to_eq_file> --host 192.168.1.50
    ````

  IP adresses will be validated before attempting connection to ensure proper format.

- To check whether the file can be parsed without connecting to the device:

    ```bash
    uv run rew2streammagic <path_to_eq_file> --dry-run
    ```

- Duration of the connection timeout in seconds can be set like this:

    ```bash
    uv run rew2streammagic <path_to_eq_file> --timeout 10
    ```

## Reset to Defaults

To reset the EQ to the default values (taken from a CXN 100) run

```bash
uv run rew2streammagic ./example_data/default.txt
```

## Example

See the `example_data/` folder for sample input files.

## Requirements

- Python 3.11+
- [aiostreammagic](https://github.com/noahhusby/aiostreammagic)
- [uv](https://docs.astral.sh/uv/) (for development)

## Tests

Run the test suite locally with `uv run pytest`. The GitHub Actions workflow
targets Python 3.11 through 3.15 on pushes and pull requests.
