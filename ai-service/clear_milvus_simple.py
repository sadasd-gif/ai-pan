"""
Simple Milvus Clear Script - No extra dependencies required
"""
import sys
import io
from pymilvus import connections, utility

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def clear_milvus():
    """Clear Milvus database"""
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
        
        # Confirm deletion
        print("\n" + "="*60)
        print("WARNING: This will delete all data in the following collections!")
        for col in collections:
            print(f"   - {col}")
        print("="*60)
        response = input("\nConfirm deletion? (type 'YES' to confirm): ")
        
        if response.strip() != "YES":
            print("Operation cancelled")
            return
        
        # Delete all collections
        print("\nStarting deletion...")
        for collection_name in collections:
            try:
                utility.drop_collection(collection_name)
                print(f"Deleted collection: {collection_name}")
            except Exception as e:
                print(f"Failed to delete collection {collection_name}: {e}")
        
        # Verify deletion
        remaining = utility.list_collections()
        if not remaining:
            print("\nMilvus database completely cleared!")
        else:
            print(f"\nWarning: {len(remaining)} collections still remain: {remaining}")
        
        # Disconnect
        connections.disconnect("default")
        print("Disconnected from Milvus")
        
    except Exception as e:
        print(f"Clear failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clear_milvus()