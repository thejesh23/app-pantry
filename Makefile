.PHONY: validate badges index

validate:
	python3 scripts/validate.py

# Rebuild visuals/badges/ from achievements.json
badges:
	python3 scripts/build_badges.py

# Rebuild manifest.json and preview.html for every category
index:
	python3 scripts/build_index.py
