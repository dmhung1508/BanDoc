#!/bin/bash
# Fix: Re-extract entities for workspace with processed documents but no entities

WORKSPACE="ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1"

echo "=== Checking workspace status ==="
echo ""

# Check documents
echo "Documents:"
curl -s "http://localhost:8503/documents?workspace=$WORKSPACE" | jq '.statuses | to_entries[] | "\(.key): \(.value | length)"'

echo ""
echo "Entities in database:"
PGPASSWORD='hung1234' psql -h localhost -U lightrag_user -d lightrag_db -t -c "
SELECT COUNT(*) FROM public.lightrag_full_entities WHERE workspace = '$WORKSPACE';
"

echo ""
echo "Relations in database:"
PGPASSWORD='hung1234' psql -h localhost -U lightrag_user -d lightrag_db -t -c "
SELECT COUNT(*) FROM public.lightrag_full_relations WHERE workspace = '$WORKSPACE';
"

echo ""
echo "=== Diagnosis ==="
echo "Issue: Documents are chunked but entities/relations were not extracted."
echo ""
echo "Possible causes:"
echo "1. Extraction stage skipped during upload"
echo "2. LLM extraction failed silently"
echo "3. Workspace was created before extraction feature was added"
echo ""
echo "=== Solutions ==="
echo ""
echo "Option 1: Re-upload document with extraction"
echo "  curl -X POST 'http://localhost:8503/documents/upload/workspace' \\"
echo "    -H 'LIGHTRAG-WORKSPACE: $WORKSPACE' \\"
echo "    -F 'file=@your_file.pdf' \\"
echo "    -F 'mode=insert'"
echo ""
echo "Option 2: Use different workspace with auto-extraction"
echo "  curl -X POST 'http://localhost:8503/documents/upload/workspace' \\"
echo "    -F 'file=@your_file.pdf' \\"
echo "    -F 'auto_extract_characters=true'"
echo ""
echo "Option 3: Manually trigger character extraction (if endpoint exists)"
echo "  curl -X POST 'http://localhost:8503/characters/auto-extract' \\"
echo "    -H 'LIGHTRAG-WORKSPACE: $WORKSPACE'"
echo ""
