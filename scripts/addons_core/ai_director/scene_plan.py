# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Validation for AI Director's declarative scene-plan format.

This module is Blender-independent. It accepts data, never Python source.
"""
import json
import math

PLAN_VERSION = 1
MAX_OPERATIONS = 100
PRIMITIVES = {
    "CUBE", "UV_SPHERE", "ICO_SPHERE", "CYLINDER", "CONE", "TORUS", "PLANE",
}
FIELDS = {"type", "name", "location", "rotation", "scale", "material"}
MATERIAL_FIELDS = {"base_color", "metallic", "roughness"}


class ScenePlanError(ValueError):
    """Invalid or unsafe scene plan."""


def _vector(value, field, minimum=-10000.0, maximum=10000.0):
    if not isinstance(value, list) or len(value) != 3:
        raise ScenePlanError("%s must contain exactly three numbers." % field)
    result = []
    for number in value:
        if isinstance(number, bool) or not isinstance(number, (int, float)):
            raise ScenePlanError("%s values must be numbers." % field)
        number = float(number)
        if not math.isfinite(number) or number < minimum or number > maximum:
            raise ScenePlanError("%s values are outside the allowed range." % field)
        result.append(number)
    return tuple(result)


def _number(value, field, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ScenePlanError("%s must be a number." % field)
    value = float(value)
    if not math.isfinite(value) or value < minimum or value > maximum:
        raise ScenePlanError("%s is outside the allowed range." % field)
    return value


def validate_plan(payload):
    """Parse and validate JSON or a decoded object into a normalized plan."""
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except (ValueError, TypeError):
            raise ScenePlanError("The AI response is not valid JSON.") from None
    if not isinstance(payload, dict) or set(payload) != {"version", "operations"}:
        raise ScenePlanError("A plan must contain only version and operations.")
    if payload["version"] != PLAN_VERSION:
        raise ScenePlanError("Unsupported scene-plan version.")
    operations = payload["operations"]
    if not isinstance(operations, list) or not operations:
        raise ScenePlanError("The plan must contain at least one operation.")
    if len(operations) > MAX_OPERATIONS:
        raise ScenePlanError("A plan cannot contain more than %d operations." % MAX_OPERATIONS)

    normalized = []
    for index, operation in enumerate(operations):
        label = "Operation %d" % (index + 1)
        if not isinstance(operation, dict) or not set(operation).issubset(FIELDS):
            raise ScenePlanError("%s contains unsupported fields." % label)
        if "type" not in operation or operation["type"] not in PRIMITIVES:
            raise ScenePlanError("%s has an unsupported primitive type." % label)
        name = operation.get("name", operation["type"].title())
        if not isinstance(name, str) or not name.strip() or len(name) > 64:
            raise ScenePlanError("%s has an invalid name." % label)
        item = {
            "type": operation["type"],
            "name": name.strip(),
            "location": _vector(operation.get("location", [0, 0, 0]), label + " location"),
            "rotation": _vector(operation.get("rotation", [0, 0, 0]), label + " rotation", -36000, 36000),
            "scale": _vector(operation.get("scale", [1, 1, 1]), label + " scale", 0.001, 1000),
        }
        material = operation.get("material")
        if material is not None:
            if not isinstance(material, dict) or not set(material).issubset(MATERIAL_FIELDS):
                raise ScenePlanError("%s has unsupported material fields." % label)
            color = material.get("base_color", [0.8, 0.8, 0.8, 1.0])
            if not isinstance(color, list) or len(color) != 4:
                raise ScenePlanError("%s material color must be RGBA." % label)
            item["material"] = {
                "base_color": tuple(_number(v, label + " color", 0, 1) for v in color),
                "metallic": _number(material.get("metallic", 0), label + " metallic", 0, 1),
                "roughness": _number(material.get("roughness", 0.5), label + " roughness", 0, 1),
            }
        normalized.append(item)
    return {"version": PLAN_VERSION, "operations": normalized}
