/**
 * Filter main characters from LightRAG API
 * Combines popular labels + person filter to get only main characters
 */

const API_BASE = 'https://graph.8am.vn';

async function getMainCharacters({
  workspace,
  token,
  maxCharacters = 15,
  minDegree = 3
}) {
  try {
    // Step 1: Get popular labels (sorted by degree)
    const popularResponse = await fetch(
      `${API_BASE}/graph/label/popular/workspace?limit=${maxCharacters * 3}`,
      {
        headers: {
          'authorization': `Bearer ${token}`,
          'lightrag-workspace': workspace
        }
      }
    );
    const popularLabels = await popularResponse.json();
    
    // Step 2: Get all person nodes
    const personsResponse = await fetch(
      `${API_BASE}/graphs/workspace/persons?max_nodes=200`,
      {
        headers: {
          'authorization': `Bearer ${token}`,
          'lightrag-workspace': workspace
        }
      }
    );
    const { persons } = await personsResponse.json();
    
    // Step 3: Create person map for quick lookup
    const personMap = new Map(persons.map(p => [p.id, p]));
    
    // Step 4: Filter main characters
    const mainCharacters = [];
    const graph = {};
    
    for (const label of popularLabels) {
      if (mainCharacters.length >= maxCharacters) break;
      
      // Check if this is a person
      const person = personMap.get(label);
      if (!person) continue;
      
      // Get node degree (number of relationships)
      try {
        const graphResponse = await fetch(
          `${API_BASE}/graphs/workspace?label=${encodeURIComponent(label)}&max_depth=1&max_nodes=100`,
          {
            headers: {
              'authorization': `Bearer ${token}`,
              'lightrag-workspace': workspace
            }
          }
        );
        const graphData = await graphResponse.json();
        
        const degree = graphData.edges?.length || 0;
        
        // Filter by minimum degree
        if (degree < minDegree) continue;
        
        mainCharacters.push({
          id: person.id,
          name: person.name,
          entity_type: person.entity_type,
          description: person.description,
          degree: degree,
          rank: mainCharacters.length + 1
        });
        
        // Store graph data for visualization
        graph[label] = {
          nodes: graphData.nodes || [],
          edges: graphData.edges || []
        };
        
      } catch (error) {
        console.warn(`Error fetching graph for ${label}:`, error);
        continue;
      }
    }
    
    console.log(`Found ${mainCharacters.length} main characters`);
    
    return {
      characters: mainCharacters,
      count: mainCharacters.length,
      filters: { minDegree, maxCharacters },
      graph: graph
    };
    
  } catch (error) {
    console.error('Error fetching main characters:', error);
    throw error;
  }
}

// Example usage
async function example() {
  const result = await getMainCharacters({
    workspace: 'ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_mkaur0xb',
    token: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJndWVzdCIsImV4cCI6MTc2OTQ4ODY2NCwicm9sZSI6Imd1ZXN0IiwibWV0YWRhdGEiOnsiYXV0aF9tb2RlIjoiZGlzYWJsZWQifX0.y3O7AZFkQej6Tj0d3PX5XBnLZK4GpBiww1wlT_VZtBY',
    maxCharacters: 15,
    minDegree: 5
  });
  
  console.log('Main Characters:', result.characters);
  console.log('Total:', result.count);
}

// For Node.js
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { getMainCharacters };
}

// For browser
if (typeof window !== 'undefined') {
  window.getMainCharacters = getMainCharacters;
}
