import json
import os
import cadquery as cq

from assembly import PART_SPECS, build_parts

CSS3_RGB = {
    "steelblue": (70, 130, 180),
    "burlywood": (222, 184, 135),
    "seagreen": (46, 139, 87),
    "darkslategray": (47, 79, 79),
    "magenta": (255, 0, 255),
    "limegreen": (50, 205, 50),
    "goldenrod": (218, 165, 32),
    "crimson": (220, 20, 60),
    "coral": (255, 127, 80),
    "darkorange": (255, 140, 0),
    "slategray": (112, 128, 144),
    "teal": (0, 128, 128),
    "mediumpurple": (147, 112, 219),
    "orangered": (255, 69, 0),
    "peru": (205, 133, 63),
    "dimgray": (105, 105, 105),
    "black": (20, 20, 20),
}


def _to_rgb_float(color_name: str) -> list[float]:
    r, g, b = CSS3_RGB.get(color_name.lower(), (180, 180, 180))
    return [round(r / 255.0, 4), round(g / 255.0, 4), round(b / 255.0, 4)]


def push_to_freecad(assembly_parts: list[tuple], out_dir: str) -> None:
    """Exports each named/colored part as a .brep and updates manifest.json last."""
    os.makedirs(out_dir, exist_ok=True)
    manifest_entries = []

    for obj, name, color in assembly_parts:
        brep_filename = f"{name}.brep"
        brep_path = os.path.join(out_dir, brep_filename)
        cq.exporters.export(obj, brep_path)
        manifest_entries.append(
            {
                "name": name,
                "file": brep_filename,
                "color": _to_rgb_float(color),
            }
        )

    # Write manifest.json last so FreeCAD only reloads after all .brep files finish writing
    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"parts": manifest_entries}, f, indent=2)

    print(f"Pushed {len(manifest_entries)} parts to FreeCAD staging folder: {out_dir}")


def build_entries(exclude=(), overrides=None):
    """Registry parts as (shape, canonical name, CSS colour) triples.

    `exclude` holds registry keys to skip. `overrides` may supply prebuilt
    shapes by key (e.g. the budget frame without blower supports). The main
    assembly is the electric-motor configuration with no exclusions; the
    archived Phase 2 pedal/engine prototype assemblies
    (prototypes/phase2_variants/) use this to swap the motor trio for their
    own drive parts."""
    excluded = set(exclude)
    parts = build_parts(keys=[s.key for s in PART_SPECS if s.key not in excluded])
    if overrides:
        parts.update(overrides)
    return [
        (parts[spec.key], spec.name, spec.color_css)
        for spec in PART_SPECS
        if spec.key in parts
    ]


def assemble_machine(exclude=(), out_subdir="freecad_live", overrides=None):
    # Build parts through the assembly registry (thresher_cad/assembly.py),
    # which owns the builder wiring, canonical names, and colours.
    assembly_parts = build_entries(exclude=exclude, overrides=overrides)

    # 1. Push the named & colored parts to FreeCAD staging
    project_dir = os.path.dirname(os.path.abspath(__file__))
    push_to_freecad(assembly_parts, os.path.join(project_dir, out_subdir))

    # 2. Also display in VS Code OCP CAD Viewer if active
    try:
        from ocp_vscode import show, Camera

        objects, names, colors = zip(*assembly_parts)
        show(
            *objects,
            names=list(names),
            colors=list(colors),
            reset_camera=Camera.RESET,
        )
    except Exception:
        pass


if __name__ == "__main__":
    import argparse

    from budget_profile import BUDGET_EXCLUDE_PARTS, control_overrides, frame_overrides

    parser = argparse.ArgumentParser(description="Push the main assembly to FreeCAD staging.")
    parser.add_argument("--profile", choices=["premium", "budget"], default="premium",
                        help="premium = full assembly into freecad_live/; budget = PHP 40k subset into freecad_live_budget/")
    args = parser.parse_args()
    if args.profile == "budget":
        assemble_machine(exclude=BUDGET_EXCLUDE_PARTS, out_subdir="freecad_live_budget",
                         overrides={**frame_overrides(), **control_overrides()})
    else:
        assemble_machine()