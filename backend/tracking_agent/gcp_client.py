"""
Google Cloud Platform Integration
Handles authentication and Google Cloud services
"""

import os
from google.cloud import storage
from google.cloud import firestore
from dotenv import load_dotenv

load_dotenv()

# GCP Configuration
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "zestact-tracking-agent")
GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME", f"{GCP_PROJECT_ID}-reports")
GCP_REGION = os.getenv("GCP_REGION", "us-central1")

print(f"📍 GCP Project: {GCP_PROJECT_ID}")
print(f"📦 GCS Bucket: {GCS_BUCKET_NAME}")
print(f"🌐 Region: {GCP_REGION}")


class GCPClient:
    """Unified GCP client for Storage and Firestore"""
    
    def __init__(self):
        self.project_id = GCP_PROJECT_ID
        self.bucket_name = GCS_BUCKET_NAME
        
        # Initialize Storage client
        try:
            self.storage_client = storage.Client(project=self.project_id)
            self.bucket = self.storage_client.bucket(self.bucket_name)
            print(f"✅ Google Cloud Storage initialized: gs://{self.bucket_name}")
        except Exception as e:
            print(f"⚠️ Could not initialize Cloud Storage: {e}")
            self.storage_client = None
            self.bucket = None
        
        # Initialize Firestore client (optional)
        try:
            self.firestore_client = firestore.Client(project=self.project_id)
            print(f"✅ Firestore initialized")
        except Exception as e:
            print(f"⚠️ Could not initialize Firestore: {e}")
            self.firestore_client = None
    
    def upload_to_gcs(self, local_file_path: str, destination_blob_name: str = None) -> str:
        """
        Upload a file to Google Cloud Storage
        
        Args:
            local_file_path: Path to local file
            destination_blob_name: Name in GCS (default: filename)
            
        Returns:
            GCS URI (gs://bucket/path/to/file)
        """
        if not self.storage_client:
            print("❌ Cloud Storage not initialized")
            return None
        
        if not destination_blob_name:
            destination_blob_name = os.path.basename(local_file_path)
        
        try:
            blob = self.bucket.blob(destination_blob_name)
            blob.upload_from_filename(local_file_path)
            gcs_uri = f"gs://{self.bucket_name}/{destination_blob_name}"
            print(f"✅ Uploaded to: {gcs_uri}")
            return gcs_uri
        except Exception as e:
            print(f"❌ Upload failed: {e}")
            return None
    
    def download_from_gcs(self, source_blob_name: str, destination_file_path: str) -> bool:
        """Download a file from Google Cloud Storage"""
        if not self.storage_client:
            print("❌ Cloud Storage not initialized")
            return False
        
        try:
            blob = self.bucket.blob(source_blob_name)
            blob.download_to_filename(destination_file_path)
            print(f"✅ Downloaded from gs://{self.bucket_name}/{source_blob_name}")
            return True
        except Exception as e:
            print(f"❌ Download failed: {e}")
            return False
    
    def list_gcs_files(self, prefix: str = "") -> list:
        """List files in GCS bucket"""
        if not self.storage_client:
            return []
        
        try:
            blobs = self.storage_client.list_blobs(self.bucket_name, prefix=prefix)
            return [blob.name for blob in blobs]
        except Exception as e:
            print(f"❌ List failed: {e}")
            return []
    
    def save_to_firestore(self, collection: str, document_id: str, data: dict) -> bool:
        """Save data to Firestore"""
        if not self.firestore_client:
            print("❌ Firestore not initialized")
            return False
        
        try:
            self.firestore_client.collection(collection).document(document_id).set(data)
            print(f"✅ Saved to Firestore: {collection}/{document_id}")
            return True
        except Exception as e:
            print(f"❌ Firestore save failed: {e}")
            return False
    
    def get_from_firestore(self, collection: str, document_id: str) -> dict:
        """Retrieve data from Firestore"""
        if not self.firestore_client:
            return None
        
        try:
            doc = self.firestore_client.collection(collection).document(document_id).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"❌ Firestore get failed: {e}")
            return None
    
    def query_firestore(self, collection: str, field: str, operator: str, value: str) -> list:
        """Query Firestore collection"""
        if not self.firestore_client:
            return []
        
        try:
            query = self.firestore_client.collection(collection)
            
            # Support common operators
            if operator == "==":
                query = query.where(field, "==", value)
            elif operator == ">":
                query = query.where(field, ">", value)
            elif operator == "<":
                query = query.where(field, "<", value)
            elif operator == ">=":
                query = query.where(field, ">=", value)
            elif operator == "<=":
                query = query.where(field, "<=", value)
            
            docs = query.stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"❌ Firestore query failed: {e}")
            return []


def get_gcp_client() -> GCPClient:
    """Factory function to create and return GCP client"""
    return GCPClient()
