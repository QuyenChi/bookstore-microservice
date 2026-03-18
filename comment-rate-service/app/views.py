from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Review
from .serializers import ReviewSerializer


class ReviewListCreate(APIView):
    def get(self, request):
        isbn = request.GET.get('book_isbn')
        customer_id = request.GET.get('customer_id')
        qs = Review.objects.all()
        if isbn:
            qs = qs.filter(book_isbn=isbn)
        if customer_id:
            qs = qs.filter(customer_id=customer_id)
        return Response(ReviewSerializer(qs, many=True).data)

    def post(self, request):
        book_isbn = request.data.get('book_isbn')
        customer_id = request.data.get('customer_id')
        if not book_isbn or not customer_id:
            return Response({'error': 'book_isbn and customer_id are required'}, status=status.HTTP_400_BAD_REQUEST)

        review, created = Review.objects.update_or_create(
            book_isbn=book_isbn,
            customer_id=customer_id,
            defaults={
                'rating': request.data.get('rating'),
                'comment': request.data.get('comment', ''),
            }
        )
        return Response(ReviewSerializer(review).data,
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class ReviewDetail(APIView):
    def delete(self, request, pk):
        try:
            Review.objects.get(pk=pk).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Review.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
