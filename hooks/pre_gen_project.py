import re
import sys

project_slug = "{{ cookiecutter.project_slug }}"

if not re.match(r"^[a-z][a-z0-9_]*$", project_slug):
    print(
        f"ERROR: project_slug must be a valid Python module name, got: {project_slug}"
    )
    sys.exit(1)
