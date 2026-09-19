.PHONY: validate badges index anatomy fetch export check-platforms new-category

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

# Package a category's assets for one platform into build/<platform>/ (git-ignored).
#   make export PLATFORM=ios
#   make export PLATFORM=web CATEGORY=fitness ARGS="--body male --photos --languages hi,es"
# CATEGORY can be left out while there is only one.
export:
	@test -n "$(PLATFORM)" || { echo "usage: make export PLATFORM=web|ios|android|flutter|react-native [CATEGORY=...] [ARGS=...]"; exit 1; }
	python3 scripts/export.py --platform $(PLATFORM) --out build/$(PLATFORM) $(if $(CATEGORY),--category $(CATEGORY)) $(ARGS)

# Compile and run each category's platform code against a real export.
# Needs the platform toolchains; skips the ones that are missing.
#   make check-platforms                              # every platform, every category
#   make check-platforms ONLY=android CATEGORY=fitness
check-platforms:
	CATEGORY=$(CATEGORY) scripts/check_platforms.sh $(ONLY)

# Start a new category from templates/category/.
#   make new-category NAME=recipes
new-category:
	@test -n "$(NAME)" || { echo "usage: make new-category NAME=recipes"; exit 1; }
	python3 scripts/new_category.py $(NAME)
