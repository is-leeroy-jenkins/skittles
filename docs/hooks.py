"""MkDocs hooks for publishing linked skill bundle files.

Purpose:
    Add source files linked by skill guides and references to the MkDocs file
    collection so strict link validation and the generated site can resolve them.
"""

from pathlib import Path

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files


def on_files(files: Files, config: MkDocsConfig) -> Files:
    """Add non-Markdown files from each skill bundle to the documentation site.

    Purpose:
        Register bundle assets at paths that mirror their locations within the
        source bundles. Markdown pages remain supplied by the documentation
        wrappers under docs/.

    Args:
        files (Files): MkDocs file collection populated from docs_dir.
        config (MkDocsConfig): Loaded MkDocs configuration.

    Returns:
        Files: File collection with linked bundle assets included.
    """
    repository_root = Path(config.docs_dir).parent
    markdown_extensions = {".md", ".markdown", ".mdown", ".mkdn", ".mkd"}

    for skill_file in (repository_root / "skills").glob("*/SKILL.md"):
        skill_directory = skill_file.parent

        for source_file in skill_directory.rglob("*"):
            if not source_file.is_file():
                continue

            if source_file.suffix.lower() in markdown_extensions:
                continue

            source_uri = source_file.relative_to(repository_root / "skills").as_posix()
            if files.get_file_from_path(source_uri) is not None:
                continue

            files.append(
                File.generated(
                    config,
                    source_uri,
                    abs_src_path=str(source_file),
                )
            )

    return files
