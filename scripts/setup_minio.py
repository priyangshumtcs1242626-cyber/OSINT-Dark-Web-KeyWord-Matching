"""
Setup MinIO buckets for screenshot and HTML storage
"""
from minio import Minio
from minio.error import S3Error
import sys

def setup_minio():
    print("\n" + "="*80)
    print("                    MinIO BUCKET SETUP")
    print("="*80)
    
    # MinIO connection details (from .env file)
    endpoint = "localhost:9000"
    access_key = "minioadmin"
    secret_key = "minioadmin123"
    
    print(f"\nConnecting to MinIO at {endpoint}...")
    
    try:
        # Create MinIO client
        client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=False
        )
        
        print("✅ Connected to MinIO successfully!")
        
        # Buckets to create
        buckets = [
            "darkweb-screenshots",
            "darkweb-html"
        ]
        
        print(f"\nCreating buckets...")
        
        for bucket in buckets:
            try:
                # Check if bucket exists
                if client.bucket_exists(bucket):
                    print(f"✅ Bucket '{bucket}' already exists")
                else:
                    # Create bucket
                    client.make_bucket(bucket)
                    print(f"✅ Created bucket '{bucket}'")
            except S3Error as e:
                print(f"❌ Error with bucket '{bucket}': {e}")
        
        print("\n" + "="*80)
        print("✅ MinIO SETUP COMPLETE!")
        print("="*80)
        print("\nBuckets created:")
        print("  • darkweb-screenshots - For screenshot storage")
        print("  • darkweb-html - For HTML archive storage")
        print("\n" + "="*80)
        print("\nNext steps:")
        print("  1. Restart crawler worker")
        print("  2. Run: python scripts/test_direct_crawl.py")
        print("  3. Screenshots will save to MinIO!")
        print("="*80 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: Could not connect to MinIO")
        print(f"   Error: {e}")
        print("\n💡 TROUBLESHOOTING:")
        print("   • Is MinIO running on port 9000?")
        print("   • Check credentials: minioadmin / minioadmin")
        print("   • Try: http://localhost:9001 in browser")
        print("\n")
        return False

if __name__ == "__main__":
    setup_minio()
