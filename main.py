"""
MapToPNG - Export map area between two coordinates as Image (Using OpenStreetMap - FREE)
No Google Maps API key needed! Uses OpenStreetMap and Folium.
Converts to PNG, JPG, WebP, and more image formats automatically.
"""

import os
import folium
from typing import Tuple, Optional
import subprocess


class MapToPNG_OSM:
    """Convert map coordinates to interactive map using OpenStreetMap (Free)"""
    
    def __init__(self):
        """Initialize MapToPNG with OpenStreetMap"""
        pass
        
    def calculate_bounds(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> dict:
        """
        Calculate bounding box from two coordinates
        
        Args:
            coord1: (latitude, longitude) tuple
            coord2: (latitude, longitude) tuple
            
        Returns:
            Dictionary with min/max lat/lng and center
        """
        lat1, lng1 = coord1
        lat2, lng2 = coord2
        
        return {
            'min_lat': min(lat1, lat2),
            'max_lat': max(lat1, lat2),
            'min_lng': min(lng1, lng2),
            'max_lng': max(lng1, lng2),
            'center_lat': (lat1 + lat2) / 2,
            'center_lng': (lng1 + lng2) / 2,
            'coord1': coord1,
            'coord2': coord2
        }
    
    def calculate_image_dimensions(self, bounds: dict, base_width: int = 1920) -> Tuple[int, int]:
        """
        Calculate image dimensions based on geographic area size
        Ensures image scale matches the actual area - smaller areas get more detail
        
        Args:
            bounds: Bounding box dictionary with min/max lat/lng
            base_width: Base width in pixels (default 1920)
            
        Returns:
            Tuple of (width, height) in pixels
        """
        # Calculate area dimensions in degrees
        lat_diff = bounds['max_lat'] - bounds['min_lat']
        lng_diff = bounds['max_lng'] - bounds['min_lng']
        
        # At the equator, 1 degree longitude = ~111 km
        # Latitude is more constant at ~111 km per degree
        # We use lng_diff as primary since it varies with latitude
        
        # Map geographic size to image size
        # Very small area (< 0.01 degrees) -> high detail (2400px wide)
        # Small area (< 0.1 degrees) -> detail (1920px wide)
        # Medium area (< 1 degree) -> standard (1440px wide)
        # Large area (< 10 degrees) -> overview (960px wide)
        # Very large area (> 10 degrees) -> far view (720px wide)
        
        area_size = max(lat_diff, lng_diff)
        
        if area_size < 0.01:
            width = 2400
        elif area_size < 0.05:
            width = 2000
        elif area_size < 0.1:
            width = 1920
        elif area_size < 0.5:
            width = 1440
        elif area_size < 1.0:
            width = 1200
        elif area_size < 5.0:
            width = 960
        elif area_size < 10.0:
            width = 720
        else:
            width = 600
        
        # Calculate height to maintain aspect ratio
        # Account for the latitude (lng varies with latitude, lat doesn't)
        import math
        lat_aspect = lat_diff
        lng_aspect = lng_diff * math.cos(math.radians(bounds['center_lat']))
        aspect_ratio = lat_aspect / max(lng_aspect, 0.001)  # Avoid division by zero
        
        height = int(width * aspect_ratio)
        
        # Ensure minimum and reasonable dimensions
        height = max(height, 400)
        height = min(height, 2400)
        width = min(width, 2400)
        
        return (width, height)
    
    def create_map(self, bounds: dict, tiles: str = 'OpenStreetMap', show_controls: bool = True) -> folium.Map:
        """
        Create Folium map with bounding box
        
        Args:
            bounds: Bounding box dictionary
            tiles: Tile provider ('OpenStreetMap', 'Stamen Terrain', 'CartoDB positron', etc.)
            show_controls: Whether to show zoom controls and attribution
            
        Returns:
            Folium map object
        """
        # Map tile names to proper folium tile references with attribution
        tile_map = {
            'OpenStreetMap': 'OpenStreetMap',
            'Stamen Terrain': 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',  # Fallback to OSM if Stamen unavailable
            'Stamen Toner': 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
            'CartoDB positron': 'https://cartodb-basemaps-a.global.ssl.fastly.net/light_all/{z}/{x}/{y}.png',
            'CartoDB voyager': 'https://cartodb-basemaps-a.global.ssl.fastly.net/full_all/{z}/{x}/{y}.png'
        }
        
        # Use the tile, fallback to OpenStreetMap if not found
        selected_tile = tile_map.get(tiles, 'OpenStreetMap')
        
        # Create map centered on the center point
        m = folium.Map(
            location=[bounds['center_lat'], bounds['center_lng']],
            tiles=selected_tile,
            zoom_start=13,
            prefer_canvas=True,
            attr='© OpenStreetMap contributors'  # Add attribution to avoid errors
        )
        
        # Remove UI controls if generating for export
        if not show_controls:
            m.get_root().html.add_child(folium.Element(
                "<style>" +
                ".leaflet-control { display: none !important; }" +
                ".leaflet-attribution { display: none !important; }" +
                ".leaflet-top { display: none !important; }" +
                ".leaflet-bottom { display: none !important; }" +
                "</style>"
            ))
        
        # Fit map to bounds with minimal padding
        # Add a small percentage padding (2%) to ensure content fits within the viewport
        lat_range = bounds['max_lat'] - bounds['min_lat']
        lng_range = bounds['max_lng'] - bounds['min_lng']
        padding_lat = lat_range * 0.01  # 1% padding on each side
        padding_lng = lng_range * 0.01  # 1% padding on each side
        
        m.fit_bounds(
            bounds=[
                [bounds['min_lat'] - padding_lat, bounds['min_lng'] - padding_lng],
                [bounds['max_lat'] + padding_lat, bounds['max_lng'] + padding_lng]
            ]
        )
        
        return m
    
    def export_to_html(self, coord1: Tuple[float, float], coord2: Tuple[float, float], 
                      output_path: str = "map.html", tiles: str = 'OpenStreetMap', show_controls: bool = True) -> str:
        """
        Export map area between two coordinates as interactive HTML
        
        Args:
            coord1: First coordinate (lat, lng)
            coord2: Second coordinate (lat, lng)
            output_path: Output HTML file path
            tiles: Map tile provider
            show_controls: Whether to show zoom controls and attribution
            
        Returns:
            Path to saved HTML file
        """
        # Validate coordinates
        if not self._validate_coordinates(coord1, coord2):
            raise ValueError("Invalid coordinates provided")
        
        # Calculate bounds
        bounds = self.calculate_bounds(coord1, coord2)
        print(f"Bounds: {bounds}")
        
        # Create map
        print("Creating map...")
        m = self.create_map(bounds, tiles=tiles, show_controls=show_controls)
        
        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Save as HTML
        m.save(output_path)
        print(f"[OK] Map exported to: {output_path}")
        
        return output_path
    
    def export_to_png(self, coord1: Tuple[float, float], coord2: Tuple[float, float], 
                     output_path: str = "map.png", tiles: str = 'OpenStreetMap',
                     width: Optional[int] = None, height: Optional[int] = None) -> str:
        """
        Export map area as PNG image
        
        Args:
            coord1: First coordinate (lat, lng)
            coord2: Second coordinate (lat, lng)
            output_path: Output file path (.png, .jpg, .jpeg, .webp, .pdf, etc.)
            tiles: Map tile provider
            width: Image width in pixels (auto-calculated if None)
            height: Image height in pixels (auto-calculated if None)
            
        Returns:
            Path to saved image file
        """
        # Validate coordinates
        if not self._validate_coordinates(coord1, coord2):
            raise ValueError("Invalid coordinates provided")
        
        # Calculate bounds
        bounds = self.calculate_bounds(coord1, coord2)
        print(f"Bounds: {bounds}")
        
        # Calculate image dimensions based on area size
        if width is None or height is None:
            calc_width, calc_height = self.calculate_image_dimensions(bounds)
            if width is None:
                width = calc_width
            if height is None:
                height = calc_height
        
        print(f"Image dimensions: {width}x{height}")
        
        # Create map (without UI controls for clean export)
        print("Creating map...")
        m = self.create_map(bounds, tiles=tiles, show_controls=False)
        
        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Save as HTML first
        html_file = output_path.replace('.png', '.html').replace('.jpg', '.html').replace('.jpeg', '.html').replace('.webp', '.html').replace('.pdf', '.html')
        if html_file == output_path:
            html_file = output_path + '.html'
        
        m.save(html_file)
        print(f"[OK] HTML map created: {html_file}")
        
        # Convert to image format
        try:
            # Try to convert HTML to image
            result = self._convert_html_to_image(html_file, output_path, width, height)
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path) / 1024
                print(f"[OK] Map exported to: {output_path} ({file_size:.1f} KB)")
                
                # Clean up HTML file
                try:
                    os.remove(html_file)
                except:
                    pass
                
                return output_path
            else:
                raise Exception("Image file was not created")
        except Exception as e:
            print(f"\n[WARNING] Image conversion failed: {e}")
            print(f"\nSolution: Install wkhtmltopdf")
            print(f"  Windows: Download from https://wkhtmltopdf.org/downloads.html")
            print(f"  Linux: sudo apt-get install wkhtmltopdf")
            print(f"  macOS: brew install wkhtmltopdf")
            print(f"\nOr install Chrome/Firefox browser for browser-based conversion:")
            print(f"  pip install selenium webdriver-manager")
            print(f"\nFallback: Your interactive HTML map is saved at: {html_file}")
            return html_file
    
    def _convert_html_to_image(self, html_file: str, output_path: str, width: Optional[int] = 1920, height: Optional[int] = 1080) -> str:
        """
        Convert HTML to image using multiple methods
        
        Args:
            html_file: Path to HTML file
            output_path: Output image path
            width: Image width
            height: Image height
            
        Returns:
            Path to image file
        """
        print(f"Converting HTML to image ({width}x{height})...")
        
        # Use Selenium with Chrome/Firefox (headless)
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options as ChromeOptions
            from selenium.webdriver.firefox.options import Options as FirefoxOptions
            import time
            import warnings
            
            # Suppress Selenium warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                
                # Try Chrome
                try:
                    chrome_options = ChromeOptions()
                    chrome_options.add_argument('--headless')
                    chrome_options.add_argument(f'--window-size={width},{height}')
                    chrome_options.add_argument('--no-sandbox')
                    chrome_options.add_argument('--disable-dev-shm-usage')
                    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
                    
                    driver = webdriver.Chrome(options=chrome_options)
                    driver.get(f'file:///{os.path.abspath(html_file).replace(chr(92), "/")}')
                    time.sleep(3)
                    
                    # Take screenshot of the entire page
                    driver.save_screenshot(output_path)
                    driver.quit()
                    print("  Using Chrome browser conversion")
                    return output_path
                except Exception as chrome_error:
                    # Try Firefox
                    try:
                        firefox_options = FirefoxOptions()
                        firefox_options.add_argument('--headless')
                        
                        driver = webdriver.Firefox(options=firefox_options)
                        driver.set_window_size(width, height)
                        driver.get(f'file:///{os.path.abspath(html_file).replace(chr(92), "/")}')
                        time.sleep(3)
                        driver.save_screenshot(output_path)
                        driver.quit()
                        print("  Using Firefox browser conversion")
                        return output_path
                    except Exception as firefox_error:
                        raise Exception(f"No image conversion method available. Chrome failed: {chrome_error}. Firefox failed: {firefox_error}")
        except Exception as e:
            raise Exception(f"Image conversion failed: {e}")
    
    def _validate_coordinates(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> bool:
        """
        Validate coordinate values
        
        Args:
            coord1: First coordinate (lat, lng)
            coord2: Second coordinate (lat, lng)
            
        Returns:
            True if coordinates are valid
        """
        try:
            lat1, lng1 = coord1
            lat2, lng2 = coord2
            
            assert -90 <= lat1 <= 90, "Latitude must be between -90 and 90"
            assert -180 <= lng1 <= 180, "Longitude must be between -180 and 180"
            assert -90 <= lat2 <= 90, "Latitude must be between -90 and 90"
            assert -180 <= lng2 <= 180, "Longitude must be between -180 and 180"
            assert (lat1, lng1) != (lat2, lng2), "Coordinates must be different"
            
            return True
        except (ValueError, AssertionError) as e:
            print(f"Coordinate validation error: {e}")
            return False


def parse_coordinates(coord_str: str) -> Tuple[float, float]:
    """
    Parse coordinate string in format "lat,lng"
    
    Args:
        coord_str: Coordinate string
        
    Returns:
        Tuple of (latitude, longitude)
    """
    try:
        parts = [float(x.strip()) for x in coord_str.split(',')]
        if len(parts) != 2:
            raise ValueError("Expected format: lat,lng")
        return tuple(parts)
    except ValueError as e:
        raise ValueError(f"Invalid coordinate format: {e}")


def get_user_input() -> Tuple[Tuple[float, float], Tuple[float, float], str, str, str]:
    """
    Get user input for coordinates, output path, format, and tile provider
    
    Returns:
        Tuple of (coord1, coord2, output_path, format, tiles)
    """
    print("\n" + "="*60)
    print("MapToPNG - OpenStreetMap to HTML (FREE - No API Key Needed!)")
    print("="*60)
    print("\nEnter coordinates in format: latitude,longitude")
    print("Example: 52.2297,21.0122 (Warsaw)")
    print("\n")
    
    # Get first coordinate
    while True:
        try:
            coord1_str = input("Enter first coordinate (lat,lng): ").strip()
            coord1 = parse_coordinates(coord1_str)
            break
        except ValueError as e:
            print(f"Error: {e}. Please try again.")
    
    # Get second coordinate
    while True:
        try:
            coord2_str = input("Enter second coordinate (lat,lng): ").strip()
            coord2 = parse_coordinates(coord2_str)
            if coord1 != coord2:
                break
            else:
                print("Error: Coordinates must be different. Please try again.")
        except ValueError as e:
            print(f"Error: {e}. Please try again.")
    
    # Get output path
    output_path = input("Enter output file path (default: map): ").strip()
    if not output_path:
        output_path = "map"
    
    # Get desired output format
    print("\nAvailable formats:")
    print("  1. HTML (interactive map)")
    print("  2. PNG (high quality image)")
    print("  3. JPG (compressed image)")
    print("  4. WebP (modern format)")
    
    while True:
        format_choice = input("\nWhat format do you want? (1-4, default: 1): ").strip()
        if not format_choice:
            format_choice = '1'
        
        format_map = {
            '1': ('html', '.html'),
            '2': ('png', '.png'),
            '3': ('jpg', '.jpg'),
            '4': ('webp', '.webp')
        }
        
        if format_choice in format_map:
            selected_format, extension = format_map[format_choice]
            # Replace extension
            output_path = output_path.rsplit('.', 1)[0] + extension if '.' in output_path else output_path + extension
            break
        else:
            print("Invalid choice. Please enter 1-4.")
    
    # Get tile provider
    print("\nAvailable tile providers:")
    print("  1. OpenStreetMap (default - best for detail)")
    print("  2. Stamen Terrain (terrain with relief)")
    print("  3. Stamen Toner (black and white minimalist)")
    print("  4. CartoDB positron (clean light gray)")
    print("  5. CartoDB voyager (detailed colored)")
    
    tile_map = {
        '1': 'OpenStreetMap',
        '2': 'Stamen Terrain',
        '3': 'Stamen Toner',
        '4': 'CartoDB positron',
        '5': 'CartoDB voyager'
    }
    
    while True:
        tile_choice = input("\nChoose tile provider (1-5, default: 1): ").strip()
        if not tile_choice:
            tile_choice = '1'
        
        if tile_choice in tile_map:
            selected_tiles = tile_map[tile_choice]
            break
        else:
            print("Invalid choice. Please enter 1-5.")
    
    return coord1, coord2, output_path, selected_format, selected_tiles


def main():
    """Main program entry point"""
    
    try:
        # Get user input
        coord1, coord2, output_path, output_format, tiles = get_user_input()
        
        # Create MapToPNG instance
        mapper = MapToPNG_OSM()
        
        # Export in the requested format
        if output_format == 'html':
            mapper.export_to_html(
                coord1, 
                coord2, 
                output_path,
                tiles=tiles
            )
            print("\n[OK] Done! Your interactive map is ready.")
            print(f"Open '{output_path}' in your web browser to view and interact with the map.")
        else:
            # For image formats (png, jpg, webp)
            mapper.export_to_png(
                coord1,
                coord2,
                output_path,
                tiles=tiles
            )
            print(f"\n[OK] Done! Your map has been exported to {output_format.upper()}.")
            print(f"File saved: {output_path}")
        
    except KeyboardInterrupt:
        print("\n\nProgram cancelled by user.")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()
