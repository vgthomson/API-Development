from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from .models import User
import json

class UploadCSVViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('upload_csv')

    def test_valid_csv_upload(self):
        csv_content = b'name,email,age\nTest User,test@example.com,30\nTestTwo User,jane@example.com,25\n'
        file = SimpleUploadedFile('valid.csv', csv_content, 'text/csv')
        response = self.client.post(self.url, {'file': file})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['saved'], 2)
        self.assertEqual(data['rejected'], 0)
        self.assertEqual(data['skipped_duplicates'], 0)
        self.assertEqual(User.objects.count(), 2)

    def test_invalid_csv_data(self):
        # empty name, invalid email, invalid age (>120)
        csv_content = b'name,email,age\n,invalid-email,150\n'
        file = SimpleUploadedFile('invalid.csv', csv_content, 'text/csv')
        response = self.client.post(self.url, {'file': file})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['saved'], 0)
        self.assertEqual(data['rejected'], 1)
        self.assertEqual(len(data['errors']), 1)
        first_error = data['errors'][0]
        self.assertIn('row', first_error)
        self.assertIn('errors', first_error)
        self.assertTrue('email' in first_error['errors'] or 'age' in first_error['errors'] or 'name' in first_error['errors'])

    def test_duplicate_email(self):
        # Pre-create a user
        User.objects.create(name='Test User', email='test@example.com', age=30)
        csv_content = b'name,email,age\nTest User,test@example.com,30\n'
        file = SimpleUploadedFile('duplicate.csv', csv_content, 'text/csv')
        response = self.client.post(self.url, {'file': file})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['saved'], 0)
        self.assertEqual(data['rejected'], 0)
        self.assertEqual(data['skipped_duplicates'], 1)
        self.assertEqual(User.objects.count(), 1)

    def test_non_csv_file(self):
        file = SimpleUploadedFile('invalid.txt', b'content', 'text/plain')
        response = self.client.post(self.url, {'file': file})
        self.assertEqual(response.status_code, 400)

    def test_empty_file(self):
        file = SimpleUploadedFile('empty.csv', b'', 'text/csv')
        response = self.client.post(self.url, {'file': file})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # no rows: nothing saved, nothing rejected, nothing skipped
        self.assertEqual(data['saved'], 0)
        self.assertEqual(data['rejected'], 0)
        self.assertEqual(data['skipped_duplicates'], 0)
