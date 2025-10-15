from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer
from rest_framework.permissions import AllowAny
import csv, io
from .models import User

@api_view(['POST'])
@permission_classes([AllowAny])
def upload_csv(request):
    file = request.FILES.get("file")
    if (not file) or  (not file.name.lower().endswith('.csv')):
        return Response(
            {
                "success": False,
                "message": "No file uploaded, Please upload a CSV file"
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        data = file.read().decode('utf-8')
    except Exception as e:
        return Response(
            {
                "success": False,
                "message": f"Can't read the file, please check the file again - {e}"
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    io_string = io.StringIO(data)
    reader = csv.DictReader(io_string)

    saved_count = 0
    rejected_count = 0
    error_list = []
    row_num = 2 

    existing_emails = set(User.objects.values_list('email', flat=True))

    for row in reader:
        if not any(row.values()):
            row_num += 1
            continue

        row = {
            column: value.strip() if value else value
            for column, value in row.items()
        }

        if row['email'] in existing_emails:
            rejected_count += 1
            error_list.append({
                    "row": row_num,
                    "errors": "email duplication"
                })
            row_num += 1
            continue

        if 'age' in row and row.get('age').isdigit():
            row['age'] = int(row.get("age"))
        
        serializer = UserSerializer(data=row)
        if serializer.is_valid():
            try:
                serializer.save()
                saved_count += 1
            except Exception as e:
                rejected_count += 1
                error_list.append({
                    "row": row_num,
                    "errors": str(e)
                })

        else:
            error_list.append({
                    "row": row_num,
                    "errors": serializer.errors
                })
            rejected_count += 1
        row_num += 1


    return Response({
        "success": True,
        "saved": saved_count,
        "rejected": rejected_count,
        "errors": error_list
    }, status=status.HTTP_200_OK)
