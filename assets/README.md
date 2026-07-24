# Project Assets

This directory contains visual assets for the Music Recommender System project.

## Contents

### Architecture Diagrams
- **architecture-diagram.png** — Exported PNG of the system architecture diagram (generated from `diagrams/architecture.mmd`)

## Usage

### Creating/Exporting Diagrams

1. **From Mermaid Live Editor**:
   - Go to [Mermaid Live Editor](https://mermaid.live)
   - Open `diagrams/architecture.mmd` content
   - Use the export feature to save as PNG
   - Save to this directory

2. **From VS Code** (with Mermaid extension):
   - Right-click on `.mmd` file → Export as PNG
   - Save to this directory

3. **From GitHub**:
   - View the `.mmd` file on GitHub
   - Right-click diagram → Save image as
   - Save to this directory

## Best Practices

- Keep PNG exports in sync with source `.mmd` files
- Always maintain the source `.mmd` file as the source of truth
- Use high resolution exports (at least 2x for retina displays)
- Include descriptive filenames (e.g., `architecture-diagram.png`, not `diagram.png`)

## Embedding in Documentation

To embed exported images in README files:

```markdown
![Architecture Diagram](assets/architecture-diagram.png)
```

However, the **source Mermaid file is always required** for maintenance and version control:

```markdown
## System Architecture

See [`diagrams/architecture.mmd`](diagrams/architecture.mmd) for the complete system architecture diagram.
```
