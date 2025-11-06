#!/usr/bin/env python3
"""
TileMetrics - 3D Tileset Analysis Tool

Analyzes 3D tilesets to extract:
- Polygon count at highest LOD
- Texture resolution statistics
- Pixel size distribution
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from geometry_analyzer import (
    calculate_pixel_size_per_triangle,
    count_polygons,
    extract_mesh_data,
)
from report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_text_report,
)
from statistics_calculator import calculate_statistics
from texture_analyzer import calculate_total_texture_resolution, extract_texture_info
from tile_content_loader import load_tile_content
from tileset_parser import (
    filter_highest_lod_tiles,
    parse_tileset_json,
    traverse_tile_tree,
)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze 3D tileset for polygon count, texture resolution, and pixel size statistics."
    )
    parser.add_argument("tileset_path", help="Path to tileset.json file")
    parser.add_argument(
        "--output-dir",
        default="./output",
        help="Directory for output reports (default: ./output)",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "csv", "all"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--geometric-error-threshold",
        type=float,
        help="Maximum geometric error for tiles to include",
    )
    return parser.parse_args()


def main():
    """Main application entry point."""
    args = parse_arguments()

    try:
        print("=" * 70)
        print("TileMetrics - 3D Tileset Analysis Tool")
        print("=" * 70)
        print()

        # 1. Load and parse tileset
        print(f"Loading tileset: {args.tileset_path}")
        tileset_path = Path(args.tileset_path)
        if not tileset_path.exists():
            print(f"Error: Tileset file not found: {tileset_path}")
            return 1

        tileset_data = parse_tileset_json(str(tileset_path))
        base_path = tileset_path.parent

        # 2. Traverse tile tree
        print("Traversing tile hierarchy...")
        root_tile = tileset_data.get("root")
        if not root_tile:
            print("Error: No root tile found in tileset")
            return 1

        all_tiles = traverse_tile_tree(root_tile, base_path=base_path)
        print(f"Found {len(all_tiles)} tiles in hierarchy")

        # 3. Filter to highest LOD tiles
        print("Filtering to highest LOD tiles...")
        highest_lod_tiles = filter_highest_lod_tiles(
            all_tiles, geometric_error_threshold=args.geometric_error_threshold
        )
        print(f"Processing {len(highest_lod_tiles)} highest LOD tiles")

        if not highest_lod_tiles:
            print("Warning: No highest LOD tiles found")
            return 1

        # 4. Process each tile
        print("\nProcessing tiles...")
        all_meshes = []
        all_textures = []
        all_triangle_data = []

        for idx, tile in enumerate(highest_lod_tiles):
            print(
                f"  [{idx + 1}/{len(highest_lod_tiles)}] Processing {tile.content_uri}..."
            )

            try:
                # Load tile content
                gltf = load_tile_content(tile.content_uri, base_path)

                # Extract mesh data
                meshes = extract_mesh_data(gltf)
                all_meshes.extend(meshes)

                # Extract texture info
                textures = extract_texture_info(gltf)
                all_textures.extend(textures)

                # Calculate pixel sizes for each mesh
                for mesh in meshes:
                    if not textures:
                        # Use default texture size if no textures
                        texture_width = 1024
                        texture_height = 1024
                    else:
                        # Use first texture dimensions
                        texture_width = textures[0].width
                        texture_height = textures[0].height

                    triangle_data = calculate_pixel_size_per_triangle(
                        mesh, texture_width, texture_height, transform=tile.transform
                    )
                    all_triangle_data.extend(triangle_data)

            except Exception as e:
                print(f"    Warning: Could not process tile {tile.content_uri}: {e}")
                continue

        # 5. Calculate aggregated results
        print("\nCalculating statistics...")
        total_polygons = count_polygons(all_meshes)
        total_texture_pixels = calculate_total_texture_resolution(all_textures)
        pixel_stats = calculate_statistics(all_triangle_data)

        print(f"  Total polygons: {total_polygons:,}")
        print(f"  Total texture pixels: {total_texture_pixels:,}")
        print(f"  Triangles with UV data: {len(all_triangle_data):,}")

        # 6. Generate reports
        print("\nGenerating reports...")
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        formats = ["text", "json", "csv"] if args.format == "all" else [args.format]

        for fmt in formats:
            if fmt == "text":
                report = generate_text_report(total_polygons, all_textures, pixel_stats)
                output_file = output_dir / "report.txt"
                with open(output_file, "w") as f:
                    f.write(report)
                print(f"  Text report: {output_file}")

                # Also print to console
                print("\n" + report)

            elif fmt == "json":
                report = generate_json_report(total_polygons, all_textures, pixel_stats)
                output_file = output_dir / "report.json"
                with open(output_file, "w") as f:
                    f.write(report)
                print(f"  JSON report: {output_file}")

            elif fmt == "csv":
                if all_triangle_data:
                    report = generate_csv_report(all_triangle_data)
                    output_file = output_dir / "triangle_data.csv"
                    with open(output_file, "w") as f:
                        f.write(report)
                    print(f"  CSV data: {output_file}")
                else:
                    print("  No triangle data to export to CSV")

        print("\n" + "=" * 70)
        print("Analysis complete!")
        print("=" * 70)

        return 0

    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user")
        return 130
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
