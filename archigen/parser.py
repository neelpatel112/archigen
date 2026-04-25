import ast
from pathlib import Path
from typing import Set, Dict, List
from .graph import DependencyGraph 

def extract_imports(file_path: Path) -> Set[str]:
    """Extract all imported module names from a Python file."""
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=str(file_path))
        except SyntaxError:
            return set()
    
    imports = set()
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split('.')[0])
    
    return imports

def scan_directory(root_path: Path, graph: DependencyGraph = None) -> Dict:
    """Scan all Python files and extract imports."""
    if graph is None:
        graph = DependencyGraph()
    
    result = {}
    
    for py_file in root_path.rglob("*.py"):
        # Skip virtual environment and cache directories
        if "venv" in str(py_file) or "__pycache__" in str(py_file):
            continue
        
        relative_path = str(py_file.relative_to(root_path))
        imports = extract_imports(py_file)
        result[relative_path] = list(imports)
        
        # Add to graph
        graph.add_dependencies(relative_path, list(imports))
    
    return result, graph

def generate_diagram(graph: DependencyGraph, output_file: str = "dependencies.md"):
    """Save diagram to a markdown file"""
    mermaid_code = graph.to_mermaid()
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("# Dependency Graph\n\n")
        f.write(mermaid_code)
        f.write("\n\n## Statistics\n\n```\n")
        f.write(str(graph.summary()))
        f.write("\n```\n")
    
    print(f"✅ Diagram saved to {output_file}")

if __name__ == "__main__":
    # Test the entire system
    print("🔍 Scanning current directory...")
    graph = DependencyGraph()
    results, graph = scan_directory(Path("."), graph)
    
    print("\n📊 Results:")
    for file, imports in results.items():
        if imports:  # Only show files with imports
            print(f"  📄 {file}")
            for imp in imports:
                print(f"     └── imports: {imp}")
    
    print(f"\n📈 Graph Statistics:")
    stats = graph.summary()
    print(f"  • Files: {stats['total_files']}")
    print(f"  • External modules: {stats['total_modules']}")
    print(f"  • Dependencies: {stats['total_dependencies']}")
    
    # Generate diagram
    generate_diagram(graph, "dependencies.md")
    
    print("\n🎉 Done! Open dependencies.md to see your diagram.")