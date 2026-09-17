"""Fitness additions to the export: the muscle map as drawing commands, and
optional content from other projects.

    --body male|female   anatomical muscle map built from MuscleMap (MIT)
    --photos             exercise photos from free-exercise-db (public domain);
                         needs `make fetch ONLY=free-exercise-db`
    --animations         looping exercise animations from Open Exercise Figures
                         (public domain); needs `make fetch ONLY=open-exercise-figures`
    --languages a,b      instruction text from exercises-dataset (MIT);
                         needs `make fetch ONLY=exercises-dataset`

scripts/export.py calls the functions here. See categories/README.md for the
hook contract.
"""

import json
import sys

from lib import ROOT, load_json, load_tool

FETCHED = ROOT / "fetched"
CATEGORY = ROOT / "categories" / "fitness"
MAPS = ROOT / "third_party" / "musclemap" / "maps"

DEFAULTS = {"body": "schematic", "photos": False, "animations": False, "languages": ""}
# Extra option sets the export check runs besides the defaults.
VARIANTS = [{"body": "male"}]


def add_arguments(parser):
    parser.add_argument("--body", default="schematic", choices=("schematic", "male", "female"), help="which muscle map to ship")
    parser.add_argument("--photos", action="store_true", help="include exercise photos from free-exercise-db")
    parser.add_argument("--animations", action="store_true", help="include looping exercise animations from Open Exercise Figures")
    parser.add_argument("--languages", default="", help="comma-separated language codes for translated instructions")


def replace_visuals(export):
    """Ship the anatomical maps in place of the schematic ones when asked."""
    body = export.options["body"]
    if body == "schematic":
        return {}
    return {("muscle-map", view): MAPS / f"{body}-{view}.svg" for view in ("front", "back")}


def add_photos(export):
    """Copy the photos of linked exercises and list them on each exercise."""
    source = FETCHED / "free-exercise-db" / "exercises"
    if not source.is_dir():
        sys.exit("Photos are not downloaded yet. Run: make fetch ONLY=free-exercise-db")
    images = {e["id"]: e["images"] for e in load_json(ROOT / "third_party" / "free-exercise-db" / "exercises.json")}
    count = 0
    for exercise in export.bundle["exercises"]:
        linked = exercise.get("free_exercise_db_id")
        if not linked:
            continue
        exercise["photos"] = []
        for number, image in enumerate(images[linked]):
            if not (source / image).is_file():
                sys.exit(f"Missing photo {image}. Run: make fetch ONLY=free-exercise-db")
            exercise["photos"].append(export.add_media(source / image, "photos", f"{exercise['id']}-{number}.jpg"))
            count += 1
    return count


def add_animations(export):
    """Copy the animation of each linked exercise and name it on the exercise."""
    source = FETCHED / "open-exercise-figures" / "animations"
    if not source.is_dir():
        sys.exit("Animations are not downloaded yet. Run: make fetch ONLY=open-exercise-figures")
    count = 0
    for exercise in export.bundle["exercises"]:
        linked = exercise.get("open_exercise_figures_id")
        if not linked:
            continue
        if not (source / f"{linked}.webp").is_file():
            sys.exit(f"Missing animation {linked}.webp. Run: make fetch ONLY=open-exercise-figures")
        exercise["animation"] = export.add_media(source / f"{linked}.webp", "animations", f"{exercise['id']}.webp")
        count += 1
    return count


def add_languages(export, languages):
    """Attach translated instruction steps from exercises-dataset to linked exercises."""
    source = FETCHED / "exercises-dataset" / "data" / "exercises.json"
    if not source.is_file():
        sys.exit("The dataset is not downloaded yet. Run: make fetch ONLY=exercises-dataset")
    records = {r["id"]: r for r in load_json(source)}
    available = sorted(next(iter(records.values()))["instruction_steps"])
    unknown = [code for code in languages if code not in available]
    if unknown:
        sys.exit(f"No such language: {', '.join(unknown)}. Available: {', '.join(available)}")
    count = 0
    for exercise in export.bundle["exercises"]:
        record = records.get(exercise.get("exercises_dataset_id"))
        if record:
            exercise["translations"] = {code: {"instructions": record["instruction_steps"][code]} for code in languages}
            count += 1
    return count


def licence_notice(export, title, about, licence):
    text = (ROOT / "LICENSES" / licence).read_text(encoding="utf-8").strip()
    export.notice(title, about, "Keep this notice in your app's acknowledgements:", "", "```", text, "```")


def extend(export):
    options = export.options
    if options["photos"]:
        export.summary["photos"] = add_photos(export)
        export.notice("Exercise photos", "From free-exercise-db (https://github.com/yuhonas/free-exercise-db),", "released into the public domain (Unlicense). No attribution is required.")
    if options["animations"]:
        export.summary["animations"] = add_animations(export)
        export.notice("Exercise animations", "From Open Exercise Figures (https://github.com/AbanoubAmir/open-exercise-figures),", "dedicated to the public domain (CC0 1.0). No attribution is required.")

    musclemap = load_tool(CATEGORY, "musclemap")
    body = options["body"]
    export.add_data("muscle-map.json", musclemap.build_muscle_map(CATEGORY) if body == "schematic" else musclemap.build_anatomical_map(body))
    if body != "schematic":
        licence_notice(export, "Muscle map", "The muscle map outlines come from MuscleMap (https://github.com/melihcolpan/MuscleMap).", "musclemap-LICENSE.txt")

    languages = [code.strip() for code in options["languages"].split(",") if code.strip()]
    if languages:
        export.summary["translated_exercises"] = add_languages(export, languages)
        licence_notice(export, "Translated instructions", "The translated exercise instructions come from exercises-dataset (https://github.com/hasaneyldrm/exercises-dataset).", "exercises-dataset-LICENSE.txt")


def check_export(out):
    """Extra assertions for scripts/checks/export_runs.py. Returns error strings."""
    errors = []
    found = list(out.rglob("muscle-map.json"))
    if not found:
        return ["muscle-map.json missing"]
    muscle_map = json.loads(found[0].read_text(encoding="utf-8"))
    for view in ("front", "back"):
        if not muscle_map["views"].get(view, {}).get("shapes"):
            errors.append(f"muscle map has no shapes for the {view} view")
    return errors
