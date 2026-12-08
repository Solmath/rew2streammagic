# Contributing

## Development setup

To work on the project locally, install [uv](https://docs.astral.sh/uv/) and
sync the development dependencies:

```bash
uv sync
```

Run the tool from the checkout with:

```bash
uv run rew2streammagic <path_to_eq_file>
```

The `example_data/` directory contains sample input files. The `peaking.txt` and
`filter_types.txt` samples include out-of-range gains and need adjustment before
they can be applied.

## Tests

Run the test suite with `uv run pytest`. The GitHub Actions workflow targets
Python 3.11 through 3.15 on pushes and pull requests.
