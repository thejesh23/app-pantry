"""Rules for prompt files that category.json cannot declare.

- A file is named after its theme.
- Prompt ids are the theme followed by 01, 02 and so on, in order, so an id
  says where the prompt lives.
- No prompt appears twice, in one theme or across themes.
- A prompt ends with a question mark or a full stop.
"""

from lib import load_json, rel


def run(category):
    errors = []
    seen = {}
    for path in sorted((category / "data" / "prompts").glob("*.json")):
        content, where = load_json(path), rel(path)
        theme = content["theme"]["id"]
        if theme != path.stem:
            errors.append(f"{where}: theme id '{theme}' must match the file name")
        for number, prompt in enumerate(content["prompts"], 1):
            expected = f"{path.stem}-{number:02d}"
            if prompt["id"] != expected:
                errors.append(f"{where}: prompt {number} should have the id '{expected}', not '{prompt['id']}'")
            if not prompt["text"].endswith(("?", ".")):
                errors.append(f"{where}: {prompt['id']}: end the prompt with a question mark or a full stop")
            key = prompt["text"].lower()
            if key in seen:
                errors.append(f"{where}: {prompt['id']}: the same prompt is already {seen[key]}")
            seen.setdefault(key, prompt["id"])
    return errors
