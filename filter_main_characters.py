#!/usr/bin/env python3
"""
Filter main characters from LightRAG API
Combines popular labels + person filter to get only main characters
"""

import requests
from typing import Dict, List, Optional
import json


def get_main_characters(
    workspace: str,
    token: str,
    max_characters: int = 15,
    min_degree: int = 3,
    api_base: str = "https://graph.8am.vn",
) -> Dict:
    """
    Get main characters only (persons with high connectivity).

    Args:
        workspace: Workspace ID
        token: Bearer token
        max_characters: Maximum number of main characters to return
        min_degree: Minimum number of relationships to be considered main character
        api_base: API base URL

    Returns:
        Dict with characters, count, filters, and workspace info
    """
    headers = {
        "authorization": f"Bearer {token}",
        "lightrag-workspace": workspace,
        "accept": "application/json",
    }

    try:
        # Step 1: Get popular labels (sorted by degree)
        print(f"Fetching top {max_characters * 3} popular labels...")
        popular_response = requests.get(
            f"{api_base}/graph/label/popular/workspace",
            headers=headers,
            params={"limit": max_characters * 3},
        )
        popular_response.raise_for_status()
        popular_labels = popular_response.json()
        print(f"Found {len(popular_labels)} popular entities")

        # Step 2: Get all person nodes
        print(f"Fetching person nodes...")
        persons_response = requests.get(
            f"{api_base}/graphs/workspace/persons",
            headers=headers,
            params={"max_nodes": 200},
        )
        persons_response.raise_for_status()
        persons_data = persons_response.json()
        persons = persons_data.get("persons", [])
        print(f"Found {len(persons)} total persons")

        # Step 3: Create person map for quick lookup
        person_map = {p["id"]: p for p in persons}

        # Step 4: Filter main characters by popularity and degree
        main_characters = []
        character_ids = set()

        for label in popular_labels:
            if len(main_characters) >= max_characters:
                break

            # Check if this is a person
            person = person_map.get(label)
            if not person:
                continue

            # Get node degree (number of relationships)
            try:
                graph_response = requests.get(
                    f"{api_base}/graphs/workspace",
                    headers=headers,
                    params={"label": label, "max_depth": 1, "max_nodes": 100},
                )
                graph_response.raise_for_status()
                graph_data = graph_response.json()

                degree = len(graph_data.get("edges", []))

                # Filter by minimum degree
                if degree < min_degree:
                    print(f"  Skipping {label} (degree={degree} < {min_degree})")
                    continue

                main_characters.append(
                    {
                        "id": person["id"],
                        "name": person["name"],
                        "entity_type": person["entity_type"],
                        "description": person["description"][:200] + "..."
                        if len(person.get("description", "")) > 200
                        else person.get("description", ""),
                        "degree": degree,
                        "rank": len(main_characters) + 1,
                    }
                )
                character_ids.add(label)

                print(
                    f"  ✓ Added {label} (degree={degree}, rank={len(main_characters)})"
                )

            except Exception as e:
                print(f"  Error fetching graph for {label}: {e}")
                continue

        # Step 5: Get relationships between main characters
        print(
            f"\nFetching relationships between {len(main_characters)} main characters..."
        )
        all_edges = []
        seen_edges = set()

        for char_label in character_ids:
            try:
                # Get detailed graph for each character
                graph_response = requests.get(
                    f"{api_base}/graphs/workspace",
                    headers=headers,
                    params={
                        "label": char_label,
                        "max_depth": 2,  # Depth 2 to get relationships
                        "max_nodes": 200,
                    },
                )
                graph_response.raise_for_status()
                graph_data = graph_response.json()

                # Build ID to label map for this subgraph
                id_to_label = {}
                for node in graph_data.get("nodes", []):
                    node_id = node["id"]
                    labels = node.get("labels", [])
                    if labels:
                        id_to_label[node_id] = labels[0]

                # Process edges
                for edge in graph_data.get("edges", []):
                    source_id = edge.get("source", "")
                    target_id = edge.get("target", "")

                    # Convert IDs to labels
                    source_label = id_to_label.get(source_id, "")
                    target_label = id_to_label.get(target_id, "")

                    # Only keep edge if both nodes are main characters
                    if source_label in character_ids and target_label in character_ids:
                        # Avoid duplicates (undirected graph)
                        edge_key = tuple(sorted([source_label, target_label]))
                        if edge_key not in seen_edges:
                            seen_edges.add(edge_key)

                            # Extract properties from edge (they're nested in 'properties' field)
                            props = edge.get("properties", {})
                            description = props.get(
                                "description", edge.get("description", "")
                            )
                            keywords = props.get("keywords", edge.get("keywords", ""))
                            weight = props.get("weight", edge.get("weight", 1.0))

                            all_edges.append(
                                {
                                    "source": source_label,
                                    "target": target_label,
                                    "description": description[:200] + "..."
                                    if len(description) > 200
                                    else description,
                                    "keywords": keywords,
                                    "weight": weight,
                                }
                            )

            except Exception as e:
                print(f"  Error fetching edges for {char_label}: {e}")
                continue

        print(f"Found {len(all_edges)} relationships between main characters")

        result = {
            "nodes": main_characters,
            "edges": all_edges,
            "count": len(main_characters),
            "edge_count": len(all_edges),
            "filters": {"min_degree": min_degree, "max_characters": max_characters},
            "workspace": workspace,
        }

        print(
            f"\n✅ Found {len(main_characters)} main characters with {len(all_edges)} relationships"
        )
        return result

    except Exception as e:
        print(f"❌ Error fetching main characters: {e}")
        raise


if __name__ == "__main__":
    # Example usage
    result = get_main_characters(
        workspace="ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_mkaur0xb",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJndWVzdCIsImV4cCI6MTc2OTQ4ODY2NCwicm9sZSI6Imd1ZXN0IiwibWV0YWRhdGEiOnsiYXV0aF9tb2RlIjoiZGlzYWJsZWQifX0.y3O7AZFkQej6Tj0d3PX5XBnLZK4GpBiww1wlT_VZtBY",
        max_characters=15,
        min_degree=5,
    )

    print("\n" + "=" * 60)
    print("MAIN CHARACTERS GRAPH:")
    print("=" * 60)

    print("\n📊 NODES (Characters):")
    print("-" * 60)
    for char in result["nodes"]:
        print(f"\n{char['rank']}. {char['name']}")
        print(f"   Type: {char['entity_type']}")
        print(f"   Connections: {char['degree']}")
        print(f"   Description: {char['description']}")

    print("\n\n🔗 EDGES (Relationships):")
    print("-" * 60)
    for i, edge in enumerate(result["edges"][:20], 1):  # Show first 20 edges
        print(f"\n{i}. {edge['source']} ⟷ {edge['target']}")
        print(f"   Description: {edge['description']}")
        if edge.get("keywords"):
            print(f"   Keywords: {edge['keywords']}")

    if len(result["edges"]) > 20:
        print(f"\n... and {len(result['edges']) - 20} more relationships")

    print("\n" + "=" * 60)
    print(
        f"Summary: {result['count']} characters, {result['edge_count']} relationships"
    )
    print(f"Filters: min_degree={result['filters']['min_degree']}")

    # Save to JSON for easy import
    import json

    output_file = "main_characters_graph.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Saved to {output_file}")
