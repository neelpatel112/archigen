import networkx as nx
from pathlib import Path
from typing import Dict, List, Set
import json
import re

class DependencyGraph:
    def __init__(self):
        self.graph = nx.DiGraph()  # Directed graph
    
    def add_dependencies(self, file_path: str, imports: List[str]):
        """Add a file and its imports to the graph"""
        # Add the file as a node
        self.graph.add_node(file_path, node_type="file")
        
        # Add each import as a node and create edge
        for imp in imports:
            self.graph.add_node(imp, node_type="module")
            self.graph.add_edge(file_path, imp, relationship="imports")
    
    def get_dependents(self, file_path: str) -> List[str]:
        """Find all files that depend on a given file"""
        if file_path in self.graph:
            return list(self.graph.successors(file_path))
        return []
    
    def get_dependencies(self, file_path: str) -> List[str]:
        """Find all imports a file depends on"""
        if file_path in self.graph:
            return list(self.graph.predecessors(file_path))
        return []
    
    def to_mermaid(self) -> str:
        """Convert graph to Mermaid diagram format - fixed version"""
        lines = ["```mermaid", "flowchart TD"]
        
        # Track added nodes to avoid duplicates
        added_nodes = set()
        added_edges = set()
        
        for source, target in self.graph.edges():
            # Get clean labels (just filename without path)
            src_label = source.split("\\")[-1].split("/")[-1].replace(".py", "")
            tgt_label = target.split("\\")[-1].split("/")[-1].replace(".py", "")
            
            # Create simple IDs using just a counter
            src_id = f"S{abs(hash(src_label)) % 1000}"
            tgt_id = f"T{abs(hash(tgt_label)) % 1000}"
            
            # Add node definition if not added
            if src_label not in added_nodes:
                lines.append(f'    {src_id}["{src_label}"]')
                added_nodes.add(src_label)
            
            if tgt_label not in added_nodes:
                lines.append(f'    {tgt_id}["{tgt_label}"]')
                added_nodes.add(tgt_label)
            
            # Add edge if not added
            edge_key = (src_id, tgt_id)
            if edge_key not in added_edges:
                lines.append(f"    {src_id} --> {tgt_id}")
                added_edges.add(edge_key)
        
        lines.append("```")
        return "\n".join(lines)
    
    def to_json(self) -> str:
        """Export graph as JSON"""
        data = {
            "nodes": list(self.graph.nodes(data=True)),
            "edges": list(self.graph.edges(data=True))
        }
        return json.dumps(data, indent=2, default=str)
    
    def summary(self) -> Dict:
        """Get graph statistics"""
        # Convert tuples to strings for JSON serialization
        most_deps = self._get_most_dependent_files(5)
        most_deps_str = [(str(f), c) for f, c in most_deps]
        
        return {
            "total_files": len([n for n, d in self.graph.nodes(data=True) if d.get('node_type') == 'file']),
            "total_modules": len([n for n, d in self.graph.nodes(data=True) if d.get('node_type') == 'module']),
            "total_dependencies": self.graph.number_of_edges(),
            "files_with_most_deps": most_deps_str
        }
    
    def _get_most_dependent_files(self, top_n: int = 5) -> List[tuple]:
        """Find files with most outgoing dependencies"""
        file_nodes = [n for n, d in self.graph.nodes(data=True) if d.get('node_type') == 'file']
        dep_counts = [(n, self.graph.out_degree(n)) for n in file_nodes]
        return sorted(dep_counts, key=lambda x: x[1], reverse=True)[:top_n]