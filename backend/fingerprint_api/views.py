from django.shortcuts import render
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from .utils import predict_from_bytes

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def predict_view(request):
    if 'image' not in request.FILES:
        return Response({"error": "image required"}, status=status.HTTP_400_BAD_REQUEST)

    f = request.FILES['image']

    try:
        label = predict_from_bytes(f.read())
        return Response(
            {"blood_group": label},
            status=status.HTTP_200_OK,
            content_type="application/json"
        )

    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content_type="application/json"
        )
