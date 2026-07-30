import os
import json
import csv
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("StorageManager")

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def sanitize_filename(name: str) -> str:
    """Sanitize query string into a safe file name."""
    clean_name = re.sub(r'[^\w\s-]', '', name.strip().lower())
    return re.sub(r'[-\s]+', '_', clean_name) or "search_result"

class StorageManager:
    """
    Offline-first storage manager.
    Primary storage: Local JSON & CSV files in data/ directory.
    Optional storage: MongoDB (only if MONGODB_URI env var is provided).
    """

    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.mongo_uri = os.environ.get("MONGODB_URI", "")
        self.db_client = None
        
        if self.mongo_uri:
            try:
                import pymongo
                self.db_client = pymongo.MongoClient(self.mongo_uri, serverSelectionTimeoutMS=2000)
                # Quick test connection
                self.db_client.admin.command('ping')
                logger.info("Successfully connected to optional MongoDB instance.")
            except Exception as e:
                logger.warning(f"MongoDB connection skipped or failed ({e}). Operating in offline mode.")
                self.db_client = None

    def save_reviews(self, query: str, reviews: list) -> dict:
        """
        Save reviews locally to JSON and CSV.
        Optionally syncs to MongoDB if configured.
        Returns dictionary with file paths and save status.
        """
        if not reviews:
            return {"status": "empty", "count": 0}

        safe_name = sanitize_filename(query)
        json_path = os.path.join(self.data_dir, f"{safe_name}.json")
        csv_path = os.path.join(self.data_dir, f"{safe_name}.csv")

        # 1. Save to JSON
        try:
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(reviews, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error writing JSON file: {e}")

        # 2. Save to CSV
        try:
            fieldnames = ["Product", "Name", "Rating", "CommentHead", "Comment"]
            with open(csv_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in reviews:
                    writer.writerow({
                        "Product": r.get("Product", query),
                        "Name": r.get("Name", "Anonymous"),
                        "Rating": r.get("Rating", "N/A"),
                        "CommentHead": r.get("CommentHead", ""),
                        "Comment": r.get("Comment", "")
                    })
        except Exception as e:
            logger.error(f"Error writing CSV file: {e}")

        # 3. Optional MongoDB Sync
        mongo_saved = False
        if self.db_client:
            try:
                db = self.db_client["flipkart_reviews"]
                col = db["scraped_data"]
                # Add query metadata
                record = {"query": query, "sanitized": safe_name, "count": len(reviews), "reviews": reviews}
                col.update_one({"sanitized": safe_name}, {"$set": record}, upsert=True)
                mongo_saved = True
            except Exception as e:
                logger.warning(f"Optional MongoDB sync skipped: {e}")

        return {
            "status": "success",
            "count": len(reviews),
            "json_path": json_path,
            "csv_path": csv_path,
            "mongo_synced": mongo_saved
        }

    def load_reviews(self, query: str) -> list:
        """
        Load cached reviews from local JSON storage if available.
        Validates cache quality so corrupted single-item entries trigger a re-scrape.
        Returns list of reviews or None if not cached.
        """
        safe_name = sanitize_filename(query)
        json_path = os.path.join(self.data_dir, f"{safe_name}.json")

        if os.path.exists(json_path):
            try:
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Reject single corrupted/fallback review entry that isn't a test item
                    if isinstance(data, list) and len(data) > 0:
                        if len(data) == 1 and data[0].get("Comment") == "No detailed text provided." and "test" not in safe_name:
                            logger.warning(f"Corrupted cache detected for '{query}'. Invalidating cache.")
                            self.delete_cache(query)
                            return None
                        logger.info(f"Loaded {len(data)} cached reviews for '{query}' from local offline storage.")
                        return data
            except Exception as e:
                logger.warning(f"Failed to read cache file {json_path}: {e}")

        return None

    def get_csv_filepath(self, query: str) -> str:
        """Get absolute path to CSV file for downloading."""
        safe_name = sanitize_filename(query)
        csv_path = os.path.join(self.data_dir, f"{safe_name}.csv")
        return csv_path if os.path.exists(csv_path) else None

    def delete_cache(self, query: str) -> bool:
        """Delete local JSON and CSV cache for a specific query."""
        safe_name = sanitize_filename(query)
        json_path = os.path.join(self.data_dir, f"{safe_name}.json")
        csv_path = os.path.join(self.data_dir, f"{safe_name}.csv")
        deleted = False
        if os.path.exists(json_path):
            os.remove(json_path)
            deleted = True
        if os.path.exists(csv_path):
            os.remove(csv_path)
            deleted = True
        return deleted

    def clear_all_cache(self) -> int:
        """Remove all stored cache files."""
        count = 0
        if os.path.exists(self.data_dir):
            for fname in os.listdir(self.data_dir):
                if fname.endswith(".json") or fname.endswith(".csv"):
                    try:
                        os.remove(os.path.join(self.data_dir, fname))
                        count += 1
                    except Exception as e:
                        logger.error(f"Error removing {fname}: {e}")
        return count

    def list_cached_queries(self) -> list:
        """Return list of all locally stored searches."""
        queries = []
        if os.path.exists(self.data_dir):
            for fname in os.listdir(self.data_dir):
                if fname.endswith(".json"):
                    queries.append(fname.replace(".json", "").replace("_", " "))
        return queries

