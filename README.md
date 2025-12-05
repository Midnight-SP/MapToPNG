# MapToPNG - Export OpenStreetMap Area as PNG/JPG/WebP

A Python program that takes two geographic coordinates and exports the map area between them as a high-quality PNG, JPG, or WebP image using OpenStreetMap (completely free, no API key needed!).

## Features

- Export map area between two coordinates as **PNG**, **JPG**, or **WebP**
- Clean, professional map exports without UI overlays
- Automatic dynamic sizing based on geographic area
- Tight bounds fitting with minimal padding
- Choose from 5 different tile providers (OpenStreetMap, Stamen Terrain, CartoDB, etc.)
- Supports latitude/longitude input
- Automatic zoom level calculation
- Browser-based rendering (uses Selenium with Chrome/Firefox)
- Input validation for coordinates
- Completely free - no API key required!
- Interactive HTML maps available via export-to-html option

## Requirements

- Python 3.8+
- Internet connection
- **Chrome or Firefox browser** (required for image conversion)

## Installation

1. Clone or download this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

The program uses Chrome or Firefox (already installed on your system) for image conversion. No additional dependencies needed!

## Usage

### Interactive Mode (Recommended)

Run the program and follow the prompts:

```bash
python main.py
```

You'll be asked to enter:
1. First coordinate (format: `latitude,longitude`)
2. Second coordinate (format: `latitude,longitude`)
3. Output file path (optional, defaults to `map`)
4. Output format (HTML, PNG, JPG, or WebP)
5. Tile provider (OpenStreetMap, Stamen Terrain, CartoDB, etc.)

### Example Run

```
MapToPNG - OpenStreetMap to PNG/JPG/WebP (FREE - No API Key Needed!)
====================================================================

Enter coordinates in format: latitude,longitude
Example: 52.2297,21.0122 (Warsaw)

Enter first coordinate (lat,lng): 52.2290,21.0100
Enter second coordinate (lat,lng): 52.2310,21.0150
Enter output file path (default: map.png): warsaw_area.png

What format do you want? (1=HTML, 2=PNG, 3=JPG, 4=WebP): 2
Enter tile provider (1=OpenStreetMap, 2=Stamen Terrain, 3=Stamen Toner, 4=CartoDB positron, 5=CartoDB voyager): 1 

Bounds: {'min_lat': 52.229, 'max_lat': 52.231, 'min_lng': 21.01, 'max_lng': 21.015, ...}
Image dimensions: 2400x1567
Creating map...
[OK] HTML map created: warsaw_area.html
Converting HTML to image (2400x1567)...
  Using Chrome browser conversion
[OK] Map exported to: warsaw_area.png (1490.3 KB)
[OK] Done! Your map is ready.
```

## Coordinate Format

Coordinates should be in the format: `latitude,longitude`

- **Latitude**: North/South position (-90 to 90)
  - Positive values are North
  - Negative values are South
- **Longitude**: East/West position (-180 to 180)
  - Positive values are East
  - Negative values are West

## Map Tile Providers

You can choose different tile providers for different map styles:
- `OpenStreetMap` - Standard OSM map (default, best for detail)
- `Stamen Terrain` - Terrain map with relief shading
- `Stamen Toner` - Black and white minimalist map
- `CartoDB positron` - Clean light gray background
- `CartoDB voyager` - Detailed colored map

## Programmatic Usage

See `example.py` for 6 working examples of using MapToPNG in your own Python code.

### Basic Example

```python
from main import MapToPNG_OSM

# Create exporter
exporter = MapToPNG_OSM()

# Export map area to PNG with automatic sizing
output_file = exporter.export_to_png(
    coord1=(52.2290, 21.0100),  # Warsaw start
    coord2=(52.2310, 21.0150),  # Warsaw end
    output_path="maps/warsaw.png",
    tiles='OpenStreetMap'
    # width and height are automatically calculated based on area size
)

print(f"Map saved to: {output_file}")
```

### Export to HTML (Interactive Map)

```python
# Export as interactive HTML map
output_file = exporter.export_to_html(
    coord1=(52.2290, 21.0100),
    coord2=(52.2310, 21.0150),
    output_path="maps/warsaw.html",
    tiles='OpenStreetMap',
    show_controls=True
)
```

## Supported Output Formats

- **PNG** - Lossless compression, best quality (recommended)
- **JPG/JPEG** - Lossy compression, smaller file size
- **WebP** - Modern format with excellent compression
- **HTML** - Interactive Leaflet.js map with zoom/pan controls

Just change the file extension or specify format in interactive mode:
```python
exporter.export_to_png(coord1, coord2, output_path="map.webp")
exporter.export_to_png(coord1, coord2, output_path="map.jpg")
```

## How Image Sizing Works

The program automatically calculates image dimensions based on the geographic area:

- **Small areas** (< 0.0001°): High resolution (up to 2400×2400 pixels)
- **Medium areas** (0.0001° - 0.01°): Standard resolution (1920×1920)
- **Large areas** (> 0.01°): Lower resolution (1024×1024 or less)

This ensures that small detailed areas get crisp, high-resolution images while large regions remain efficient to process.

The map bounds fit tightly to your selected area with only 1% padding.

## Troubleshooting

### Chrome/Firefox browser not found
The program requires Chrome or Firefox to convert HTML to images.

Install one of these browsers:
- **Chrome**: https://www.google.com/chrome/
- **Firefox**: https://www.mozilla.org/firefox/
- **Chromium**: `choco install chromium` (Windows) or `apt install chromium` (Linux)

### "No such file or directory: map.png"
The output directory will be created automatically, but ensure you have write permissions.

### Coordinates out of range
Ensure both coordinates are within valid ranges:
- Latitude: -90 to 90
- Longitude: -180 to 180

### Image conversion is slow
Browser initialization takes a few seconds on first run. Subsequent conversions are faster. Large maps may take longer to render.

### White/blank image output
Ensure you have a stable internet connection. The program downloads map tiles from OpenStreetMap servers.

## How It Works

1. Takes two geographic coordinates
2. Calculates the bounding box and optimal image dimensions
3. Generates a clean HTML map using Folium (no UI overlays)
4. Fits the map tightly to the selected area (1% padding)
5. Renders the HTML using Chrome or Firefox (via Selenium)
6. Converts the rendered map to the selected format (PNG/JPG/WebP/PDF)
7. Returns the path to the saved image file

All without requiring any API keys or paying anything!

## Performance Notes

- Browser initialization: 2-3 seconds on first run
- Subsequent conversions: 3-5 seconds each
- Image quality depends on browser rendering
- Larger dimensions take slightly longer to process
- WebP format provides best compression-to-quality ratio

## Output Examples

Running `example.py` generates 6 example maps:
- `warsaw.png` (2400×1567, 1.5 MB) - City center
- `manhattan.png` (2000×2400, 4.7 MB) - Large urban area
- `london.jpg` (2000×2400, 3.5 MB) - JPEG format
- `sf.webp` (2000×2400, 5.5 MB) - WebP format
- `sydney_harbour.png` (2000×1204, 1.5 MB) - Mixed aspect ratio
- `venice_detail.png` (2400×2400, 2.0 MB) - High detail small area

## License

MIT License - feel free to use and modify as needed.

## Support

For more information:
- **OpenStreetMap**: [openstreetmap.org](https://www.openstreetmap.org/)
- **Folium Documentation**: [folium.readthedocs.io](https://folium.readthedocs.io/)
- **Selenium Documentation**: [selenium.dev](https://selenium.dev/)
