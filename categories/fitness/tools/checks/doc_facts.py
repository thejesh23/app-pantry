"""Numbers quoted in the documentation must match the data.

The READMEs and guides say things like "142 exercises" and "98 of 142". Those
sentences go stale the moment an exercise is added. Each claim below is a
sentence fragment with the numbers left as placeholders; the check fills them
in from the data and expects to find the result in the file. When it fails,
update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("README.md", "{exercises} exercises, {workouts} workouts, {programs} programs, {achievements} achievements"),
    ("README.md", "{icons} icons, front and back muscle maps, {illustrations} illustrations, {badges} badges"),
    ("categories/fitness/README.md", "{muscles} muscles, each in a body region"),
    ("categories/fitness/README.md", "{equipment} equipment types"),
    ("categories/fitness/README.md", "{exercises} exercises in {exercise_files} files"),
    ("categories/fitness/README.md", "{workouts} workout templates"),
    ("categories/fitness/README.md", "{programs} multi-week programs"),
    ("categories/fitness/README.md", "{achievements} achievements with tiers"),
    ("categories/fitness/README.md", "{photos} of the {exercises} exercises have one"),
    ("categories/fitness/README.md", "{translations} of the {exercises} exercises have one"),
    ("categories/fitness/README.md", "{animations} of the {exercises} exercises have one"),
    ("categories/fitness/README.md", "{equipment_icons} icons, each named after an equipment id"),
    ("categories/fitness/README.md", "{badges} achievement badges"),
    ("categories/fitness/BLUEPRINT.md", "Looping animations exist for {animations} exercises"),
    ("categories/fitness/BLUEPRINT.md", "Photos exist for {photos} through"),
    ("categories/fitness/BLUEPRINT.md", "Together they cover {moving} exercises; the other {still} have text"),
    ("categories/fitness/BLUEPRINT.md", "steps for {translations} exercises are available"),
    ("platforms/README.md", "`free_exercise_db_id` ({photos} of {exercises})"),
    ("platforms/README.md", "`open_exercise_figures_id` ({animations} of {exercises})"),
    ("platforms/README.md", "`exercises_dataset_id` ({translations} of {exercises})"),
    ("platforms/web.md", "{animations} of the {exercises} exercises get an `animation`"),
    ("platforms/web.md", "{moving} exercises have something that moves; the other {still} have text"),
    ("platforms/web.md", "// {exercises} items"),
    ("platforms/ios.md", "{equipment_icons} of the {equipment} equipment ids have an icon"),
    ("platforms/android.md", "{equipment_icons} of the {equipment} equipment ids have an icon"),
    ("platforms/android.md", "links all {icons} drawables"),
    ("upstreams/README.md", "{animations} of the {exercises} curated exercises link to one"),
]


def facts(category):
    data, visuals = category / "data", category / "visuals"
    files = sorted((data / "exercises").glob("*.json"))
    exercises = [ex for path in files for ex in load_json(path)["exercises"]]
    photos = [ex for ex in exercises if ex.get("free_exercise_db_id")]
    animations = [ex for ex in exercises if ex.get("open_exercise_figures_id")]
    moving = [ex for ex in exercises if ex.get("free_exercise_db_id") or ex.get("open_exercise_figures_id")]
    return {
        "exercises": len(exercises),
        "exercise_files": len(files),
        "workouts": len(list((data / "workouts").glob("*.json"))),
        "programs": len(list((data / "programs").glob("*.json"))),
        "muscles": len(load_json(data / "muscles.json")["muscles"]),
        "equipment": len(load_json(data / "equipment.json")["equipment"]),
        "achievements": len(load_json(data / "achievements.json")["achievements"]),
        "photos": len(photos),
        "animations": len(animations),
        "translations": sum(1 for ex in exercises if ex.get("exercises_dataset_id")),
        "moving": len(moving),
        "still": len(exercises) - len(moving),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "equipment_icons": len(list((visuals / "icons" / "equipment").glob("*.svg"))),
        "illustrations": len(list((visuals / "illustrations").glob("*.svg"))),
        "badges": len(list((visuals / "badges").glob("*.svg"))),
    }


def run(category):
    errors = []
    numbers = facts(category)
    texts = {}
    for file, claim in CLAIMS:
        path = ROOT / file
        if not path.is_file():
            errors.append(f"{file}: missing, but tools/checks/doc_facts.py expects a claim in it")
            continue
        if file not in texts:
            texts[file] = re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))
        expected = claim.format(**numbers)
        if expected not in texts[file]:
            errors.append(f'{file}: expected to find "{expected}". If the data changed, update that sentence')
    return errors
