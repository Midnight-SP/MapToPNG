"""
Example usage of MapToPNG programmatically (non-interactive)
Creates maps in various image formats (PNG, JPG, WebP, PDF, etc.)
"""

import os
from main import MapToPNG_OSM

# Create output directory for examples
os.makedirs('examples', exist_ok=True)

# Create mapper instance
mapper = MapToPNG_OSM()

# Example 1: Warsaw city center as PNG
print("Example 1: Warsaw city center")
try:
    coord1 = (52.2290, 21.0100)
    coord2 = (52.2310, 21.0150)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/warsaw.png",
        tiles='OpenStreetMap'
    )
    print("[OK] Warsaw map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


# Example 2: Manhattan as PNG
print("Example 2: Manhattan")
try:
    coord1 = (40.7000, -74.0100)
    coord2 = (40.7200, -73.9900)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/manhattan.png",
        tiles='OpenStreetMap'
    )
    print("[OK] Manhattan map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


# Example 3: London as JPG
print("Example 3: London as JPG")
try:
    coord1 = (51.5000, -0.1500)
    coord2 = (51.5200, -0.1300)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/london.jpg",
        tiles='CartoDB positron'
    )
    print("[OK] London map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


# Example 4: San Francisco as WebP
print("Example 4: San Francisco as WebP")
try:
    coord1 = (37.7500, -122.4900)
    coord2 = (37.8000, -122.4400)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/sf.webp",
        tiles='OpenStreetMap'
    )
    print("[OK] San Francisco map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


# Example 5: Sydney Harbour as PNG
print("Example 5: Sydney Harbour")
try:
    coord1 = (-33.8600, 151.2000)
    coord2 = (-33.8700, 151.2200)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/sydney_harbour.png",
        tiles='CartoDB voyager'
    )
    print("[OK] Sydney map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


# Example 6: Venice, Italy as PNG
print("Example 6: Venice, Italy - small detailed area")
try:
    coord1 = (45.4333, 12.3361)
    coord2 = (45.4350, 12.3380)
    
    mapper.export_to_png(
        coord1, 
        coord2, 
        output_path="examples/venice_detail.png",
        tiles='OpenStreetMap'
    )
    print("[OK] Venice map created!\n")
except Exception as e:
    print(f"Error: {e}\n")


print("="*60)
print("[OK] All examples completed!")
print("Check the 'examples' folder for the generated maps.")
print("Supported formats: PNG, JPG, JPEG, WebP, PDF, and more!")
print("="*60)
