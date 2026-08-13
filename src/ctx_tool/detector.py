import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def detect_project_type(root_path: Optional[Path] = None) -> Tuple[str, Dict[str, Any]]:
    """Detect project language, framework, and metadata from root directory."""
    root = (root_path or Path.cwd()).resolve()

    metadata: Dict[str, Any] = {
        "language": "Unknown",
        "framework": "Generic",
        "key_dependencies": [],
        "version": "0.1.0",
    }

    # Python
    if (root / "pyproject.toml").exists() or (root / "setup.py").exists() or (root / "requirements.txt").exists():
        metadata["language"] = "Python"
        deps = []
        if (root / "requirements.txt").exists():
            try:
                content = (root / "requirements.txt").read_text(encoding="utf-8")
                for line in content.splitlines():
                    line = line.strip()
                    if line and not line.startswith("#") and not line.startswith("-"):
                        pkg = re.split(r"[<>=!~;#]", line)[0].strip()
                        if pkg:
                            deps.append(pkg)
            except Exception:
                pass

        if (root / "pyproject.toml").exists():
            try:
                content = (root / "pyproject.toml").read_text(encoding="utf-8")
                if "fastapi" in content.lower():
                    metadata["framework"] = "FastAPI"
                elif "django" in content.lower():
                    metadata["framework"] = "Django"
                elif "flask" in content.lower():
                    metadata["framework"] = "Flask"
            except Exception:
                pass

        metadata["key_dependencies"] = deps[:10]
        return "Python", metadata

    # Node.js / JavaScript / TypeScript
    if (root / "package.json").exists():
        try:
            pkg_data = json.loads((root / "package.json").read_text(encoding="utf-8"))
            is_ts = (root / "tsconfig.json").exists()
            metadata["language"] = "TypeScript" if is_ts else "JavaScript"

            all_deps = {
                **pkg_data.get("dependencies", {}),
                **pkg_data.get("devDependencies", {}),
            }

            if "next" in all_deps:
                metadata["framework"] = "Next.js"
            elif "react" in all_deps:
                metadata["framework"] = "React"
            elif "vue" in all_deps:
                metadata["framework"] = "Vue"
            elif "express" in all_deps:
                metadata["framework"] = "Express"
            elif "@nestjs/core" in all_deps:
                metadata["framework"] = "NestJS"

            metadata["key_dependencies"] = list(all_deps.keys())[:10]
            metadata["version"] = pkg_data.get("version", "0.1.0")
        except Exception:
            metadata["language"] = "JavaScript/TypeScript"

        return metadata["language"], metadata

    # Rust
    if (root / "Cargo.toml").exists():
        metadata["language"] = "Rust"
        metadata["framework"] = "Cargo Project"
        return "Rust", metadata

    # Go
    if (root / "go.mod").exists():
        metadata["language"] = "Go"
        metadata["framework"] = "Go Module"
        return "Go", metadata

    # Java / Kotlin
    if (root / "pom.xml").exists() or (root / "build.gradle").exists() or (root / "build.gradle.kts").exists():
        metadata["language"] = "Java/Kotlin"
        metadata["framework"] = "Maven/Gradle"
        return "Java/Kotlin", metadata

    # C# / .NET
    if list(root.glob("*.csproj")) or list(root.glob("*.sln")):
        metadata["language"] = "C#"
        metadata["framework"] = ".NET Project"
        return "C#", metadata

    # Ruby
    if (root / "Gemfile").exists():
        metadata["language"] = "Ruby"
        return "Ruby", metadata

    # PHP
    if (root / "composer.json").exists():
        metadata["language"] = "PHP"
        return "PHP", metadata

    return "Generic", metadata
