import os
import unittest
import json
import time
from application import app, storage_manager

class TestFlipkartScraper(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_01_home_page(self):
        """Test home page loads successfully."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Flipkart Review Intelligence', response.data)

    def test_02_health_check(self):
        """Test API health check endpoint."""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('storage_mode', data)

    def test_03_offline_storage(self):
        """Test saving and loading reviews locally in storage manager."""
        query = "test_item_unique"
        test_reviews = [
            {
                "Product": "Test Product",
                "Name": "John Doe",
                "Rating": "5",
                "CommentHead": "Superb Quality",
                "Comment": "This is a test comment for offline storage testing."
            }
        ]
        res = storage_manager.save_reviews(query, test_reviews)
        self.assertEqual(res['status'], 'success')
        self.assertTrue(os.path.exists(res['json_path']))
        self.assertTrue(os.path.exists(res['csv_path']))

        loaded = storage_manager.load_reviews(query)
        self.assertIsNotNone(loaded)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]['Name'], "John Doe")

    def test_04_review_route_and_caching_speed(self):
        """Test review search route and sub-second caching."""
        start_time = time.time()
        response = self.app.get('/review?content=iphone15')
        duration = time.time() - start_time

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Scraped Reviews for', response.data)
        
        # Second request should hit cache and be sub-second (< 0.1s)
        start_cache_time = time.time()
        response_cached = self.app.get('/review?content=iphone15')
        cache_duration = time.time() - start_cache_time

        self.assertEqual(response_cached.status_code, 200)
        self.assertLess(cache_duration, 0.5, f"Cache response took too long: {cache_duration}s")
        self.assertIn(b'Source: Offline Cache', response_cached.data)

    def test_05_api_and_download_endpoints(self):
        """Test JSON REST API and CSV Download endpoints."""
        api_res = self.app.get('/api/reviews?q=iphone15')
        self.assertEqual(api_res.status_code, 200)
        api_data = json.loads(api_res.data)
        self.assertIn('reviews', api_data)

        dl_res = self.app.get('/download/iphone15')
        self.assertEqual(dl_res.status_code, 200)
        self.assertEqual(dl_res.content_type, 'text/csv; charset=utf-8')

if __name__ == '__main__':
    unittest.main()
