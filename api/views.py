import csv, io
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializers import UserSerializer

class UploadCSVView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, *args, **kwargs):
        file = request.FILES.get('file')
        if not file or not file.name.lower().endswith('.csv'):
            return Response({"error": "Only CSV files are allowed."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            text_file = io.TextIOWrapper(file.file, encoding='utf-8')
            csv_reader = csv.DictReader(text_file)
        except Exception as e:
            return Response({"error": f"Error reading CSV: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        saved_count = 0
        rejected_count = 0
        skipped_duplicates = 0
        validation_errors = []

        batch = []
        batch_size = 5000  # adjust depending on memory

        for row_num, row in enumerate(csv_reader, start=1):
            # normalize and strip values
            row = {k: v.strip() if isinstance(v, str) else v for k, v in row.items()}

            # use serializer for validation
            serializer = UserSerializer(data=row)
            if serializer.is_valid():
                batch.append(User(**serializer.validated_data))
            else:
                rejected_count += 1
                validation_errors.append({
                    'row': row_num,
                    'data': row,
                    'errors': serializer.errors
                })
                continue

            # insert batch if full
            if len(batch) >= batch_size:
                try:
                    before_count = User.objects.count()
                    User.objects.bulk_create(batch, ignore_conflicts=True)
                    after_count = User.objects.count()
                    inserted = after_count - before_count
                    saved_count += inserted
                    skipped_duplicates += (len(batch) - inserted)
                    batch = []
                except Exception:
                    skipped_duplicates += len(batch)
                    batch = []

        # insert remaining rows
        if batch:
            try:
                before_count = User.objects.count()
                User.objects.bulk_create(batch, ignore_conflicts=True)
                after_count = User.objects.count()
                inserted = after_count - before_count
                saved_count += inserted
                skipped_duplicates += (len(batch) - inserted)
            except Exception:
                skipped_duplicates += len(batch)

        response_data = {
            "saved": saved_count,
            "rejected": rejected_count,
            "skipped_duplicates": skipped_duplicates,
            "errors": validation_errors
        }

        return Response(response_data, status=status.HTTP_200_OK)
