.PHONY: validate badges index anatomy fetch export check-platforms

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
	python3 categories/fitness/tools/build_anatomy.py

# Download the large third-party files into fetched/ (git-ignored).
# `make fetch` gets everything; `make fetch ONLY=exercises-dataset` gets one.
fetch:
	python3 scripts/fetch.py $(if $(ONLY),$(ONLY),--everything)

# Package the assets for one platform into build/<platform>/ (git-ignored).
#   make export PLATFORM=ios
#   make export PLATFORM=web ARGS="--body male --photos --languages hi,es"
export:
	@test -n "$(PLATFORM)" || { echo "usage: make export PLATFORM=web|ios|android|flutter|react-native [ARGS=...]"; exit 1; }
	python3 scripts/export.py --platform $(PLATFORM) --out build/$(PLATFORM) $(ARGS)

# Compile and run the reference code in platforms/ against a real export.
# Needs the platform toolchains; skips the ones that are missing.
#   make check-platforms            # all
#   make check-platforms ONLY=android
check-platforms:
	scripts/check_platforms.sh $(ONLY)
