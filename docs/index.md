
![](https://github.com/is-leeroy-jenkins/skittles/blob/main/docs/img/skittles_portfolio.png)

# Skittles

Skittles contains 54 independent agent skill bundles for finding, retrieving, and interpreting public data and authorized documents, plus customized tools for application workflows.

Each bundle has its own `SKILL.md`. Some bundles also include Python scripts, reference documentation, and dependency files. Follow the selected guide for that bundle's installation and runtime requirements.

## Browse and install

- [Available skills](skills.md)
- [Available on-board tools](tools.md)

- [Full skill catalog and installation guide](https://github.com/is-leeroy-jenkins/skittles/blob/main/README.md#-skill-index)
- [README](https://github.com/is-leeroy-jenkins/skittles/blob/main/README.md)
- [Source repository](https://github.com/is-leeroy-jenkins/skittles)

## On-board tools

The `on-board` bundle exposes the `onboard_tools` package for local shell execution, Python execution, browser control, hosted search, file search, code interpretation, and image generation.

- [On-board skill guide](https://github.com/is-leeroy-jenkins/skittles/blob/main/on-board/SKILL.md)
- [On-board tool reference](https://github.com/is-leeroy-jenkins/skittles/blob/main/on-board/references/REFERENCE.md)

Hosted operations require `OPENAI_API_KEY`. Local commands and browser actions run with the permissions of the host application.

## Build this documentation

Install the documentation dependencies from the repository root, then run MkDocs:

```console
python -m pip install -r requirements.txt
python -m mkdocs serve
```

Build the static site with link validation enabled:

```console
python -m mkdocs build --strict
```
