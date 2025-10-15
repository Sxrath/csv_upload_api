from rest_framework.test import APITestCase
from rest_framework import status
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import User

valid_csv = """name,age,email
Sarath,30,sarath.sk@example.com
Sajan,25,sajan.k@example.com
Ram,42,ram.ram@example.com
"""

invalid_csv = """name,age,email
,30,noname@example.com
TestName,abc,test@example.com
raj,25,
"""

mixed_csv = """name,age,email
raj,160, raj@gmail.com
bertin,30, bertingmail.com
correct, 40, correct@gmail.com
"""

url = '/api/upload/'
class CsvTestCase(APITestCase):
    def test_upload_valid_csv(self):
        csv_file = SimpleUploadedFile(
            "valid.csv",
            valid_csv.encode('utf-8'),
            content_type="text/csv"
        )

        response = self.client.post(url, {'file': csv_file}, format='multipart')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['saved'], 3)
        self.assertEqual(response.data['rejected'], 0)
        self.assertEqual(User.objects.count(), 3)

    def test_upload_invalid_csv(self):
        csv_file = SimpleUploadedFile(
            "invalid.csv",
            invalid_csv.encode(),
            content_type="text/csv"
        )

        response = self.client.post(url, {'file': csv_file}, format='multipart')

        self.assertEqual(response.data['saved'], 0)
        self.assertEqual(response.data['rejected'], 3)
        self.assertEqual(User.objects.count(), 0)

    def test_upload_mixed_csv(self):
        csv_file = SimpleUploadedFile(
            "invalid.csv",
            mixed_csv.encode(),
            content_type="text/csv"
        )

        response = self.client.post(url, {'file': csv_file}, format='multipart')

        self.assertEqual(response.data['saved'], 1)
        self.assertEqual(response.data['rejected'], 2)
        self.assertEqual(User.objects.count(), 1)