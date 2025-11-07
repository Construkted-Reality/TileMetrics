"""Geometry analyzer for extracting and analyzing mesh data."""

from dataclasses import dataclass
from typing import List, Optional

import numpy as np
from pygltflib import GLTF2, BufferFormat


@dataclass
class MeshData:
    """Extracted mesh geometry data."""

    positions: np.ndarray  # Shape: (n_vertices, 3) - XYZ positions
    indices: np.ndarray  # Shape: (n_triangles, 3) - Triangle vertex indices
    uvs: Optional[np.ndarray] = None  # Shape: (n_vertices, 2) - UV coordinates
    normals: Optional[np.ndarray] = None  # Shape: (n_vertices, 3)


@dataclass
class TrianglePixelData:
    """Pixel size data for a single triangle."""

    world_area: float  # Square meters (or scene units)
    uv_area: float  # UV space area (0-1 range)
    texture_width: int
    texture_height: int
    pixel_size: float  # Meters per pixel (or scene units per pixel)
    texel_density: float  # Pixels per square meter


def extract_mesh_data(gltf: GLTF2) -> List[MeshData]:
    """
    Extract mesh geometry from glTF object.

    Args:
        gltf: GLTF2 object from pygltflib

    Returns:
        List of MeshData objects, one per primitive

    Notes:
        - Handles accessor/bufferView indirection
        - Converts buffer data to numpy arrays
        - Extracts POSITION, TEXCOORD_0, indices
    """
    meshes = []

    if gltf.meshes is None:
        return meshes

    # Track used bufferViews to avoid conflicts in inference
    used_bufferviews = set()

    # Process each mesh
    for mesh in gltf.meshes:
        for primitive in mesh.primitives:
            # Extract positions (required)
            if "POSITION" not in primitive.attributes.__dict__:
                continue

            position_accessor_idx = primitive.attributes.POSITION
            positions = _extract_accessor_data(gltf, position_accessor_idx, used_bufferviews)

            if positions is None or len(positions) == 0:
                continue

            positions = positions.reshape(-1, 3)

            # Extract indices
            if primitive.indices is not None:
                indices = _extract_accessor_data(gltf, primitive.indices, used_bufferviews)
                if indices is None:
                    continue
                # Reshape to triangles
                indices = indices.reshape(-1, 3)
            else:
                # No indices - create sequential indices
                n_vertices = len(positions)
                indices = np.arange(n_vertices).reshape(-1, 3)

            # Extract UVs (optional)
            uvs = None
            if (
                hasattr(primitive.attributes, "TEXCOORD_0")
                and primitive.attributes.TEXCOORD_0 is not None
            ):
                uvs = _extract_accessor_data(gltf, primitive.attributes.TEXCOORD_0, used_bufferviews)
                if uvs is not None:
                    uvs = uvs.reshape(-1, 2)

            # Extract normals (optional)
            normals = None
            if (
                hasattr(primitive.attributes, "NORMAL")
                and primitive.attributes.NORMAL is not None
            ):
                normals = _extract_accessor_data(gltf, primitive.attributes.NORMAL, used_bufferviews)
                if normals is not None:
                    normals = normals.reshape(-1, 3)

            mesh_data = MeshData(
                positions=positions, indices=indices, uvs=uvs, normals=normals
            )
            meshes.append(mesh_data)

    return meshes


def _infer_bufferview_for_accessor(
    gltf: GLTF2, accessor_idx: int, used_bufferviews: Optional[set] = None
) -> Optional[int]:
    """
    Attempt to infer the correct bufferView for an accessor without one.
    
    This is a heuristic approach for handling malformed glTF files where
    accessor.bufferView is None but buffer data exists.
    
    Args:
        gltf: GLTF2 object
        accessor_idx: Index of the accessor
        used_bufferviews: Set of bufferView indices already assigned (to avoid reuse)
        
    Returns:
        Inferred bufferView index, or None if inference fails
        
    Strategy:
        1. Calculate expected byte size for accessor
        2. Find bufferView with closest matching size (not just larger)
        3. Check if data type alignment is correct
        4. Prefer unused bufferViews to avoid conflicts
    """
    if accessor_idx >= len(gltf.accessors):
        return None
        
    if used_bufferviews is None:
        used_bufferviews = set()
        
    accessor = gltf.accessors[accessor_idx]
    
    # Component sizes in bytes
    component_type_map = {
        5120: 1,  # BYTE
        5121: 1,  # UNSIGNED_BYTE
        5122: 2,  # SHORT
        5123: 2,  # UNSIGNED_SHORT
        5125: 4,  # UNSIGNED_INT
        5126: 4,  # FLOAT
    }
    
    # Number of components per type
    type_component_count = {
        "SCALAR": 1,
        "VEC2": 2,
        "VEC3": 3,
        "VEC4": 4,
        "MAT2": 4,
        "MAT3": 9,
        "MAT4": 16,
    }
    
    # Calculate expected size
    component_size = component_type_map.get(accessor.componentType, 0)
    component_count = type_component_count.get(accessor.type, 0)
    
    if component_size == 0 or component_count == 0:
        return None
        
    expected_size = accessor.count * component_count * component_size
    
    # Find matching bufferView
    if gltf.bufferViews is None:
        return None
    
    # Find best match: prefer exact size match, then closest larger size
    best_match = None
    best_size_diff = float('inf')
    
    for bv_idx, buffer_view in enumerate(gltf.bufferViews):
        # Skip if already used
        if bv_idx in used_bufferviews:
            continue
            
        # Check if size is sufficient
        if buffer_view.byteLength >= expected_size:
            # Check alignment (offset should be divisible by component size)
            offset = buffer_view.byteOffset or 0
            if offset % component_size == 0:
                # Calculate size difference
                size_diff = buffer_view.byteLength - expected_size
                
                # Prefer closer matches
                if size_diff < best_size_diff:
                    best_size_diff = size_diff
                    best_match = bv_idx
                    
                    # If exact match, use it immediately
                    if size_diff == 0:
                        break
    
    return best_match


def _extract_accessor_data(
    gltf: GLTF2, accessor_idx: int, used_bufferviews: Optional[set] = None
) -> Optional[np.ndarray]:
    """Extract data from a glTF accessor."""
    if accessor_idx is None or accessor_idx >= len(gltf.accessors):
        return None

    if used_bufferviews is None:
        used_bufferviews = set()

    accessor = gltf.accessors[accessor_idx]
    
    # Handle missing bufferView reference (malformed glTF files)
    bufferview_idx = accessor.bufferView
    if bufferview_idx is None:
        # Attempt heuristic inference
        bufferview_idx = _infer_bufferview_for_accessor(gltf, accessor_idx, used_bufferviews)
        if bufferview_idx is not None:
            print(f"    Info: Inferred bufferView {bufferview_idx} for accessor {accessor_idx}")
            used_bufferviews.add(bufferview_idx)
        else:
            print(f"    Warning: Accessor {accessor_idx} has no bufferView and inference failed")
            return None
    
    buffer_view = gltf.bufferViews[bufferview_idx]
    buffer = gltf.buffers[buffer_view.buffer]

    # Get buffer data
    if hasattr(gltf, "_glb_data") and gltf._glb_data:
        buffer_data = gltf._glb_data
    elif buffer.uri and buffer.uri.startswith("data:"):
        # Data URI
        import base64

        header, data = buffer.uri.split(",", 1)
        buffer_data = base64.b64decode(data)
    else:
        # External file - not supported in this simple implementation
        return None

    # Calculate offset
    offset = buffer_view.byteOffset or 0
    if accessor.byteOffset:
        offset += accessor.byteOffset

    # Determine data type
    component_type_map = {
        5120: (np.int8, 1),
        5121: (np.uint8, 1),
        5122: (np.int16, 2),
        5123: (np.uint16, 2),
        5125: (np.uint32, 4),
        5126: (np.float32, 4),
    }

    if accessor.componentType not in component_type_map:
        return None

    dtype, component_size = component_type_map[accessor.componentType]

    # Determine number of components
    type_component_count = {
        "SCALAR": 1,
        "VEC2": 2,
        "VEC3": 3,
        "VEC4": 4,
        "MAT2": 4,
        "MAT3": 9,
        "MAT4": 16,
    }

    if accessor.type not in type_component_count:
        return None

    component_count = type_component_count[accessor.type]

    # Extract data
    byte_length = accessor.count * component_count * component_size
    data_bytes = buffer_data[offset : offset + byte_length]

    # Convert to numpy array
    data = np.frombuffer(data_bytes, dtype=dtype)

    return data


def calculate_triangle_area_3d(v0: np.ndarray, v1: np.ndarray, v2: np.ndarray) -> float:
    """
    Calculate area of triangle in 3D space.

    Args:
        v0, v1, v2: Triangle vertices as (3,) arrays [x, y, z]

    Returns:
        Area in square units

    Formula:
        area = 0.5 * ||cross(v1-v0, v2-v0)||
    """
    edge1 = v1 - v0
    edge2 = v2 - v0
    cross_product = np.cross(edge1, edge2)
    area = 0.5 * np.linalg.norm(cross_product)
    return float(area)


def calculate_triangle_area_2d(
    uv0: np.ndarray, uv1: np.ndarray, uv2: np.ndarray
) -> float:
    """
    Calculate area of triangle in 2D UV space.

    Args:
        uv0, uv1, uv2: Triangle UV coordinates as (2,) arrays [u, v]

    Returns:
        Area in UV space (unitless, 0-1 range typically)

    Formula:
        area = 0.5 * |((u1-u0)*(v2-v0) - (u2-u0)*(v1-v0))|
    """
    u1_u0 = uv1[0] - uv0[0]
    v1_v0 = uv1[1] - uv0[1]
    u2_u0 = uv2[0] - uv0[0]
    v2_v0 = uv2[1] - uv0[1]

    area = 0.5 * abs(u1_u0 * v2_v0 - u2_u0 * v1_v0)
    return float(area)


def count_polygons(meshes: List[MeshData]) -> int:
    """
    Count total number of triangles across all meshes.

    Args:
        meshes: List of MeshData objects

    Returns:
        Total triangle count
    """
    total = 0
    for mesh in meshes:
        total += len(mesh.indices)
    return total


def calculate_pixel_size_per_triangle(
    mesh: MeshData,
    texture_width: int,
    texture_height: int,
    transform: Optional[np.ndarray] = None,
) -> List[TrianglePixelData]:
    """
    Calculate pixel size for each triangle in mesh.

    Args:
        mesh: MeshData with positions, indices, and UVs
        texture_width: Width of texture in pixels
        texture_height: Height of texture in pixels
        transform: Optional 4x4 transform matrix to apply to positions

    Returns:
        List of TrianglePixelData for each triangle

    Notes:
        - Skips triangles without UV coordinates
        - Skips degenerate triangles (zero area)
        - Applies transform if provided
    """
    results = []

    # Skip if no UVs
    if mesh.uvs is None:
        return results

    # Apply transform to positions if provided
    positions = mesh.positions.copy()
    if transform is not None:
        # Convert to homogeneous coordinates
        ones = np.ones((len(positions), 1))
        positions_h = np.hstack([positions, ones])

        # Apply transform
        transform_mat = np.array(transform).reshape(4, 4, order="F")
        positions_transformed = (transform_mat @ positions_h.T).T

        # Convert back to 3D
        positions = positions_transformed[:, :3] / positions_transformed[:, 3:]

    # Process each triangle
    for tri_indices in mesh.indices:
        # Get vertex indices
        i0, i1, i2 = tri_indices

        # Get 3D positions
        v0 = positions[i0]
        v1 = positions[i1]
        v2 = positions[i2]

        # Calculate world space area
        world_area = calculate_triangle_area_3d(v0, v1, v2)

        # Skip degenerate triangles
        if world_area < 1e-10:
            continue

        # Get UV coordinates
        uv0 = mesh.uvs[i0]
        uv1 = mesh.uvs[i1]
        uv2 = mesh.uvs[i2]

        # Calculate UV space area
        uv_area = calculate_triangle_area_2d(uv0, uv1, uv2)

        # Skip if UV area is zero
        if uv_area < 1e-10:
            continue

        # Calculate pixels allocated to this triangle
        pixels_allocated = uv_area * texture_width * texture_height

        # Calculate pixel size (meters per pixel)
        pixel_size = np.sqrt(world_area / pixels_allocated)

        # Calculate texel density (pixels per square meter)
        texel_density = pixels_allocated / world_area

        result = TrianglePixelData(
            world_area=world_area,
            uv_area=uv_area,
            texture_width=texture_width,
            texture_height=texture_height,
            pixel_size=pixel_size,
            texel_density=texel_density,
        )
        results.append(result)

    return results
