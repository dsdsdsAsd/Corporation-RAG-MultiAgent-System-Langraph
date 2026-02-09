
import json
import os
from dotenv import load_dotenv
from supabase import create_client

from backend.config.settings import settings

def export_raw_chunks():
    """
    Exports raw text chunks for Chapter 27 directly from the database 
    into a simple JSON array of strings.
    """
    supabase_url = settings.supabase_url
    supabase_key = settings.supabase_key
    
    if not supabase_url or not supabase_key:
        print("Error: Supabase credentials not found in settings")
        return

    supabase = create_client(supabase_url, supabase_key)

    print("Fetching raw chunks for Chapter 27...")
    
    # Execute query to get content for Chapter 27
    response = supabase.table("knowledge_base") \
        .select("content") \
        .eq("metadata->>chapter", "27") \
        .order("id") \
        .execute()

    # Extract just the text content into a list
    raw_chunks = [item['content'] for item in response.data]

    # Save as specific 'raw_array' JSON
    output_file = "CH27_RAW_CHUNKS.json"
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(raw_chunks, f, ensure_ascii=False, indent=2)

    print(f"Successfully exported {len(raw_chunks)} chunks to {output_file}")
    print("Format is strictly: [ \"text1\", \"text2\", ... ]")

if __name__ == "__main__":
    export_raw_chunks()
