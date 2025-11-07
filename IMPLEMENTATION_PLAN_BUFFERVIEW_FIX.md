# Implementation Plan: Hybrid BufferView Fix

## Overview
Implement a hybrid solution that combines defensive null checking with intelligent heuristic recovery for malformed GLB files where `accessor.bufferView` is `None`.

## Implementation Strategy

### Phase 1: Add Heuristic BufferView Inference Function
Create a new helper function `_infer_bufferview_for_accessor()` that attempts to intelligently map accessors to bufferViews based on:
- Expected data size calculations
- Byte offset alignment
- Data type compatibility
- BufferView availability

### Phase 2: Modify `_extract_accessor_data()` Function
Update the existing function to:
1. Check if `accessor.bufferView` is `None`
2. If `None`, attempt heuristic inference
3. Log appropriate warnings for both cases
4. Return `None` only if recovery fails

### Phase 3: Add Comprehensive Logging
Implement detailed logging to track:
- When heuristic inference is triggered
- Success/failure of inference attempts
- Which bufferView was inferred
- Files that couldn't be recovered

## Detailed Implementation

### 1. New Helper Function: `_infer_bufferview_for_accessor()`

**Location:** [`src/geometry_analyzer.py`](src/geometry_analyzer.py) (before `_extract_accessor_data()`)

**Function Signature:**
```python
def _infer_bufferview_for_accessor(
    gltf: GLTF2, 
    accessor_idx: int
) -> Optional[int]:
```

**Algorithm:**
1. Calculate expected byte size for the accessor
2. Iterate through available bufferViews
3. For each bufferView:
   - Check if size is sufficient
   - Verify byte offset alignment matches component size
   - Check if bufferView hasn't been used by another accessor
4. Return first matching bufferView index or None

**Key Calculations:**
- Component sizes: `{5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}`
- Type component counts: `{"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}`
- Expected size: `accessor.count × component_count × component_size`

### 2. Modified `_extract_accessor_data()` Function

**Changes to Line 107-114:**

**Before:**
```python
def _extract_accessor_data(gltf: GLTF2, accessor_idx: int) -> Optional[np.ndarray]:
    """Extract data from a glTF accessor."""
    if accessor_idx is None or accessor_idx >= len(gltf.accessors):
        return None

    accessor = gltf.accessors[accessor_idx]
    buffer_view = gltf.bufferViews[accessor.bufferView]  # CRASHES HERE
    buffer = gltf.buffers[buffer_view.buffer]
```

**After:**
```python
def _extract_accessor_data(gltf: GLTF2, accessor_idx: int) -> Optional[np.ndarray]:
    """Extract data from a glTF accessor."""
    if accessor_idx is None or accessor_idx >= len(gltf.accessors):
        return None

    accessor = gltf.accessors[accessor_idx]
    
    # Handle missing bufferView reference
    bufferview_idx = accessor.bufferView
    if bufferview_idx is None:
        # Attempt heuristic inference
        bufferview_idx = _infer_bufferview_for_accessor(gltf, accessor_idx)
        if bufferview_idx is not None:
            print(f"    Info: Inferred bufferView {bufferview_idx} for accessor {accessor_idx}")
        else:
            print(f"    Warning: Accessor {accessor_idx} has no bufferView and inference failed")
            return None
    
    buffer_view = gltf.bufferViews[bufferview_idx]
    buffer = gltf.buffers[buffer_view.buffer]
```

### 3. Logging Strategy

**Levels:**
- **Info:** Successful heuristic inference (helps user understand recovery)
- **Warning:** Failed inference (explains why data is missing)

**Format:**
- Indented with 4 spaces to align with existing tile processing output
- Clear, concise messages
- Include relevant indices for debugging

## Testing Strategy

### Unit Tests
Create test cases in [`tests/test_geometry_analyzer.py`](tests/test_geometry_analyzer.py):

1. **Test normal accessor** (with bufferView)
2. **Test malformed accessor** (bufferView = None, successful inference)
3. **Test unrecoverable accessor** (bufferView = None, failed inference)
4. **Test sparse accessor** (ensure we don't break existing functionality)

### Integration Tests
1. Run against actual tileset: `tiled_models/body_tiles10/tileset.json`
2. Verify that previously failing tiles now process successfully
3. Check output statistics are non-zero
4. Validate generated reports

### Expected Outcomes
- **Before fix:** 264 tiles fail, 0 polygons, 0 textures
- **After fix:** Most/all tiles process, non-zero polygon counts, texture data extracted

## Implementation Checklist

- [ ] Implement `_infer_bufferview_for_accessor()` function
- [ ] Add component size and type count mappings
- [ ] Implement size calculation logic
- [ ] Implement bufferView matching algorithm
- [ ] Modify `_extract_accessor_data()` to use inference
- [ ] Add null check for `accessor.bufferView`
- [ ] Add logging for inference attempts
- [ ] Add logging for inference failures
- [ ] Test with sample GLB file (5/302.glb)
- [ ] Run full tileset analysis
- [ ] Verify non-zero outputs
- [ ] Update documentation

## Risk Mitigation

### Potential Issues
1. **Incorrect inference:** Heuristic might map wrong bufferView
2. **Performance:** Additional processing for each accessor
3. **False positives:** Might process corrupted data

### Mitigations
1. Conservative matching criteria (size + alignment)
2. Minimal overhead (only when bufferView is None)
3. Logging helps identify problematic files

## Success Criteria

✓ No crashes on malformed GLB files
✓ Successful data extraction from recoverable files
✓ Clear logging of inference attempts
✓ Non-zero polygon and texture counts in output
✓ Backward compatible with well-formed files

## Rollback Plan

If the implementation causes issues:
1. The changes are isolated to `_extract_accessor_data()` and new helper function
2. Can easily revert to simple null check (Solution 1)
3. All changes are in a single file: [`src/geometry_analyzer.py`](src/geometry_analyzer.py)

## Timeline

- **Implementation:** 30-45 minutes
- **Testing:** 15-30 minutes
- **Documentation:** 10-15 minutes
- **Total:** ~1-1.5 hours

## Next Steps

1. Switch to Code mode
2. Implement the changes
3. Test with actual tileset
4. Verify outputs
5. Document results