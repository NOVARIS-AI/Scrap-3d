# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Apply validated AI Director scene plans using an explicit Blender allowlist."""
import bpy

from .scene_plan import validate_plan


def _create_primitive(kind):
    creators = {
        "CUBE": bpy.ops.mesh.primitive_cube_add,
        "UV_SPHERE": bpy.ops.mesh.primitive_uv_sphere_add,
        "ICO_SPHERE": bpy.ops.mesh.primitive_ico_sphere_add,
        "CYLINDER": bpy.ops.mesh.primitive_cylinder_add,
        "CONE": bpy.ops.mesh.primitive_cone_add,
        "TORUS": bpy.ops.mesh.primitive_torus_add,
        "PLANE": bpy.ops.mesh.primitive_plane_add,
    }
    creators[kind]()


def _assign_material(obj, values):
    material = bpy.data.materials.new(name=obj.name + " AI Material")
    material.diffuse_color = values["base_color"]
    material.use_nodes = True
    principled = material.node_tree.nodes.get("Principled BSDF")
    if principled is not None:
        principled.inputs["Base Color"].default_value = values["base_color"]
        principled.inputs["Metallic"].default_value = values["metallic"]
        principled.inputs["Roughness"].default_value = values["roughness"]
    if obj.data.materials:
        obj.data.materials[0] = material
    else:
        obj.data.materials.append(material)


def apply_scene_plan(payload):
    """Validate the complete plan before creating any objects.

    Only allowlisted mesh primitives, transforms and basic material properties
    are supported. No Python, filesystem, network, operators-by-name or deletion
    commands can be expressed in the plan.
    """
    plan = validate_plan(payload)
    created = []
    for operation in plan["operations"]:
        _create_primitive(operation["type"])
        obj = bpy.context.object
        obj.name = operation["name"]
        obj.location = operation["location"]
        obj.rotation_euler = tuple(value * 0.017453292519943295 for value in operation["rotation"])
        obj.scale = operation["scale"]
        if "material" in operation:
            _assign_material(obj, operation["material"])
        created.append(obj.name)
    return created
