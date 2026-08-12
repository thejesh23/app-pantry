.PHONY: validate badges index anatomy fetch

validate:
	python3 scripts/validate.py

# Rebuild visuals/badges/ from achievements.json
badges:
	python3 scripts/build_badges.py

# Rebuild manifest.json, preview.html and the catalogue pages for every category
index:
	python3 scripts/build_index.py
	python3 scripts/build_catalog.py

# Rebuild the anatomical muscle maps from the vendored MuscleMap paths
anatomy:
	python3 scripts/build_anatomy.py

# Download the large third-party files into fetched/ (git-ignored).
# `make fetch` gets everything; `make fetch ONLY=exercises-dataset` gets one.
fetch:
	python3 scripts/fetch.py $(if $(ONLY),$(ONLY),--everything)
