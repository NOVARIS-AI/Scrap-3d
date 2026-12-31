# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bounded, read-only scene summaries; Blender-independent for testing."""
import math
MAX_OBJECTS = 200
MAX_NAME_LENGTH = 80
MAX_MATERIALS_PER_OBJECT = 8

def _number(value):
    try: n = float(value)
    except (TypeError, ValueError, OverflowError): return 0.0
    return n if math.isfinite(n) else 0.0

def _vector(value):
    try: return [_number(value[i]) for i in range(3)]
    except (TypeError, IndexError, KeyError): return [0.0, 0.0, 0.0]

def _record(obj):
    result = {"name": str(getattr(obj,"name","Unnamed"))[:MAX_NAME_LENGTH],
      "type": str(getattr(obj,"type","UNKNOWN"))[:24],
      "location": _vector(getattr(obj,"location",None)),
      "rotation": _vector(getattr(obj,"rotation_euler",None)),
      "scale": _vector(getattr(obj,"scale",None)),
      "dimensions": _vector(getattr(obj,"dimensions",None))}
    materials=[]
    try:
        for slot in list(getattr(obj,"material_slots",()))[:MAX_MATERIALS_PER_OBJECT]:
            mat=getattr(slot,"material",None)
            if mat is not None: materials.append(str(getattr(mat,"name","Material"))[:MAX_NAME_LENGTH])
    except (TypeError,RuntimeError): pass
    result["materials"]=materials
    return result

def summarize_scene(scene, selected_objects=(), max_objects=MAX_OBJECTS):
    """Return metadata only; never serialize mesh data, paths, or secrets."""
    limit=max(1,min(int(max_objects),MAX_OBJECTS))
    try: objects=list(getattr(scene,"objects",()))
    except (TypeError,RuntimeError): objects=[]
    selected=list(selected_objects or ())
    records=[_record(obj) for obj in objects[:limit]]
    return {"schema_version":1,"scene":str(getattr(scene,"name","Scene"))[:MAX_NAME_LENGTH],
      "object_count":len(objects),"objects_returned":len(records),"truncated":len(objects)>limit,
      "selected_object_names":[str(getattr(obj,"name","Unnamed"))[:MAX_NAME_LENGTH] for obj in selected[:limit]],
      "objects":records,"read_only":True}
