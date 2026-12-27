# Media Credits

Media Credits is a local-first JSON manifest and attribution exporter for images,
music, footage, and other creative assets. It helps keep provenance notes together;
it does **not** determine whether a use is legally permitted or guarantee license
compatibility.

## Install

```powershell
python -m pip install .
```

Python 3.10 or newer is required. The tool has no runtime dependencies.

## Quick start

```powershell
media-credits init media-credits.json
```

Add assets to the manifest:

```json
{
  "schema_version": 1,
  "assets": [
    {
      "id": "intro-music",
      "path": "assets/intro.mp3",
      "creator": "Example Artist",
      "license": "CC BY 4.0",
      "attribution": "Intro music by Example Artist",
      "source_url": "https://example.org/track"
    }
  ]
}
```

Then validate and export:

```powershell
media-credits validate media-credits.json --check-files
media-credits export media-credits.json --output CREDITS.md
```

Keep the manifest and files in a trusted project directory. Record license details
from the asset provider and review the resulting credits before publication.

## Development

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
