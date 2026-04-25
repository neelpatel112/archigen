# Dependency Graph

```mermaid
flowchart TD
    S719["cli"]
    T384["rich"]
    S719 --> T384
    T497["pathlib"]
    S719 --> T497
    T57["typer"]
    S719 --> T57
    T440["typing"]
    S719 --> T440
    T733["parser"]
    S719 --> T733
    T514["graph"]
    S719 --> T514
    T86["json"]
    S514 --> T86
    T790["networkx"]
    S514 --> T790
    S514 --> T497
    S514 --> T440
    T241["re"]
    S514 --> T241
    S733 --> T440
    T313["ast"]
    S733 --> T313
    S733 --> T514
    S733 --> T497
    S201["__init__"]
    S201 --> T733
    S201 --> T514
    S789["example"]
    S789 --> T86
    T926["os"]
    S789 --> T926
    T764["sys"]
    S789 --> T764
    S789 --> T497
```

## Statistics

```
{'total_files': 5, 'total_modules': 12, 'total_dependencies': 21, 'files_with_most_deps': [('archigen\\cli.py', 6), ('archigen\\graph.py', 5), ('archigen\\parser.py', 4), ('sample_repo\\example.py', 4), ('archigen\\__init__.py', 2)]}
```
