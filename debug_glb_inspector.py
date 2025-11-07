#!/usr/bin/env python3
"""
GLB File Inspector - Diagnostic tool to analyze GLB file structure
Specifically checking for accessor.bufferView issues and sparse accessors
"""

import sys
from pygltflib import GLTF2

def inspect_glb(filepath):
    """Load and inspect a GLB file to diagnose accessor.bufferView issues"""
    
    print(f"=" * 80)
    print(f"Inspecting GLB file: {filepath}")
    print(f"=" * 80)
    
    try:
        # Load the GLB file
        gltf = GLTF2.load(filepath)
        print(f"\n✓ Successfully loaded GLB file")
        
        # Basic file info
        print(f"\n{'=' * 80}")
        print("BASIC FILE INFORMATION")
        print(f"{'=' * 80}")
        print(f"Asset version: {gltf.asset.version if gltf.asset else 'N/A'}")
        print(f"Number of scenes: {len(gltf.scenes) if gltf.scenes else 0}")
        print(f"Number of nodes: {len(gltf.nodes) if gltf.nodes else 0}")
        print(f"Number of meshes: {len(gltf.meshes) if gltf.meshes else 0}")
        print(f"Number of accessors: {len(gltf.accessors) if gltf.accessors else 0}")
        print(f"Number of bufferViews: {len(gltf.bufferViews) if gltf.bufferViews else 0}")
        print(f"Number of buffers: {len(gltf.buffers) if gltf.buffers else 0}")
        
        # Analyze accessors in detail
        print(f"\n{'=' * 80}")
        print("ACCESSOR ANALYSIS")
        print(f"{'=' * 80}")
        
        if gltf.accessors:
            accessors_with_bufferview = 0
            accessors_without_bufferview = 0
            sparse_accessors = 0
            
            for idx, accessor in enumerate(gltf.accessors):
                has_bufferview = accessor.bufferView is not None
                is_sparse = accessor.sparse is not None
                
                if has_bufferview:
                    accessors_with_bufferview += 1
                else:
                    accessors_without_bufferview += 1
                    
                if is_sparse:
                    sparse_accessors += 1
                
                # Print detailed info for accessors without bufferView
                if not has_bufferview:
                    print(f"\n  Accessor #{idx} (NO bufferView):")
                    print(f"    - Type: {accessor.type}")
                    print(f"    - Component Type: {accessor.componentType}")
                    print(f"    - Count: {accessor.count}")
                    print(f"    - bufferView: {accessor.bufferView}")
                    print(f"    - byteOffset: {accessor.byteOffset}")
                    print(f"    - Is Sparse: {is_sparse}")
                    
                    if is_sparse:
                        print(f"    - Sparse Info:")
                        print(f"      - Count: {accessor.sparse.count}")
                        print(f"      - Indices bufferView: {accessor.sparse.indices.bufferView}")
                        print(f"      - Values bufferView: {accessor.sparse.values.bufferView}")
            
            print(f"\n  Summary:")
            print(f"    - Accessors with bufferView: {accessors_with_bufferview}")
            print(f"    - Accessors WITHOUT bufferView: {accessors_without_bufferview}")
            print(f"    - Sparse accessors: {sparse_accessors}")
        else:
            print("  No accessors found in file")
        
        # Analyze meshes and their primitives
        print(f"\n{'=' * 80}")
        print("MESH ANALYSIS")
        print(f"{'=' * 80}")
        
        if gltf.meshes:
            for mesh_idx, mesh in enumerate(gltf.meshes):
                print(f"\n  Mesh #{mesh_idx}:")
                print(f"    - Name: {mesh.name if mesh.name else 'Unnamed'}")
                print(f"    - Number of primitives: {len(mesh.primitives) if mesh.primitives else 0}")
                
                if mesh.primitives:
                    for prim_idx, primitive in enumerate(mesh.primitives):
                        print(f"\n    Primitive #{prim_idx}:")
                        print(f"      - Mode: {primitive.mode}")
                        print(f"      - Material: {primitive.material}")
                        
                        if primitive.attributes:
                            print(f"      - Attributes:")
                            for attr_name, accessor_idx in primitive.attributes.__dict__.items():
                                if accessor_idx is not None:
                                    accessor = gltf.accessors[accessor_idx]
                                    has_bv = accessor.bufferView is not None
                                    is_sparse = accessor.sparse is not None
                                    print(f"        - {attr_name}: accessor[{accessor_idx}] "
                                          f"(bufferView: {has_bv}, sparse: {is_sparse})")
                        
                        if primitive.indices is not None:
                            accessor = gltf.accessors[primitive.indices]
                            has_bv = accessor.bufferView is not None
                            is_sparse = accessor.sparse is not None
                            print(f"      - Indices: accessor[{primitive.indices}] "
                                  f"(bufferView: {has_bv}, sparse: {is_sparse})")
        else:
            print("  No meshes found in file")
        
        # BufferView analysis
        print(f"\n{'=' * 80}")
        print("BUFFERVIEW ANALYSIS")
        print(f"{'=' * 80}")
        
        if gltf.bufferViews:
            for idx, bv in enumerate(gltf.bufferViews):
                print(f"\n  BufferView #{idx}:")
                print(f"    - Buffer: {bv.buffer}")
                print(f"    - Byte Length: {bv.byteLength}")
                print(f"    - Byte Offset: {bv.byteOffset}")
                print(f"    - Byte Stride: {bv.byteStride}")
                print(f"    - Target: {bv.target}")
        else:
            print("  No bufferViews found in file")
        
        print(f"\n{'=' * 80}")
        print("DIAGNOSIS")
        print(f"{'=' * 80}")
        
        if gltf.accessors:
            accessors_without_bv = [i for i, acc in enumerate(gltf.accessors) 
                                   if acc.bufferView is None]
            sparse_count = sum(1 for acc in gltf.accessors if acc.sparse is not None)
            
            if accessors_without_bv:
                print(f"\n⚠ Found {len(accessors_without_bv)} accessor(s) without bufferView")
                print(f"  Accessor indices: {accessors_without_bv}")
                
                if sparse_count > 0:
                    print(f"\n✓ Found {sparse_count} sparse accessor(s)")
                    print(f"  This is likely a SPARSE ACCESSOR issue")
                    print(f"  Sparse accessors don't require a bufferView for base data")
                    print(f"  They only need bufferViews for sparse.indices and sparse.values")
                else:
                    print(f"\n✗ No sparse accessors found")
                    print(f"  This may indicate a malformed GLB file")
            else:
                print(f"\n✓ All accessors have bufferView properties")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error loading GLB file: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python debug_glb_inspector.py <path_to_glb_file>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    success = inspect_glb(filepath)
    sys.exit(0 if success else 1)