import unittest
from app import create_app, db
from app.posts.models import Post

class PostTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_create_post(self):
        response = self.client.post('/post/create', data={
            'title': 'My first TDD post',
            'content': 'This is TDD!',
            'publish_date': '2025-01-01T12:00', 
            'category': 'tech',
            'enabled': 'y'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        
        self.assertIn(b'Post successfully created', response.data)
        
        post = db.session.query(Post).filter_by(title='My first TDD post').first()
        self.assertIsNotNone(post)
        self.assertEqual(post.content, 'This is TDD!')

if __name__ == '__main__':
    unittest.main()