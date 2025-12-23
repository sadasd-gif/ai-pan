"""
Auto Clear Milvus Script - No confirmation required
"""
import sys
import io
from pymilvus import connections, utility

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def clear_milvus():
    """Clear Milvus database automatically"""
    try:
        print("Starting to clear Milvus database...")
        
        # Connect to Milvus
        connections.connect(
            alias="default",
            host="localhost",
            port="19530"
        )
        print("Connected to Milvus: localhost:19530")
        
        # Get all collections
        collections = utility.list_collections()
        print(f"Found {len(collections)} collections: {collections}")
        
        if not collections:
            print("No collections found, database is already empty")
            return
        
        # Delete all collections automatically
        print("\nDeleting all collections...")
        for collection_name in collections:
            try:
                utility.drop_collection(collection_name)
                print(f"[OK] Deleted collection: {collection_name}")
            except Exception as e:
                print(f"[ERROR] Failed to delete collection {collection_name}: {e}")
        
        # Verify deletion
        remaining = utility.list_collections()
        if not remaining:
            print("\n[SUCCESS] Milvus database completely cleared!")
        else:
            print(f"\n[WARNING] {len(remaining)} collections still remain: {remaining}")
        
        # Disconnect
        connections.disconnect("default")
        print("Disconnected from Milvus")
        
    except Exception as e:
        print(f"[ERROR] Clear failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clear_milvus()