from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Claim, ClaimStatusHistory
from .serializers import (
    ClaimSerializer,
    ClaimListSerializer,
    UpdateClaimStatusSerializer,
)


class ClaimListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # BUG: No pagination — returns ALL claims in the database at once.
        # On a production system with millions of records this will cause OOM / timeout.
        # BUG: No select_related('submitted_by') — causes N+1 DB queries.
        claims = Claim.objects.all()
        serializer = ClaimListSerializer(claims, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ClaimSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ClaimDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        claim = get_object_or_404(Claim, pk=pk)
        serializer = ClaimSerializer(claim)
        return Response(serializer.data)

    def put(self, request, pk):
        claim = get_object_or_404(Claim, pk=pk)
        if claim.submitted_by != request.user:
            return Response(
                {"detail": "You do not have permission to edit this claim."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if claim.status != 'PENDING':
            return Response(
                {"detail": "Only pending claims can be edited."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ClaimSerializer(claim, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateClaimStatusView(APIView):
    permission_classes = [IsAuthenticated]

    VALID_TRANSITIONS = {
        'PENDING': ['UNDER_REVIEW'],
        'UNDER_REVIEW': ['APPROVED', 'REJECTED'],
        'APPROVED': [],
        'REJECTED': [],
    }

    def post(self, request, pk):
        claim = get_object_or_404(Claim, pk=pk)
        serializer = UpdateClaimStatusSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        new_status = serializer.validated_data['status']
        old_status = claim.status

        # BUG: The transition validation below is intentionally bypassed —
        # the VALID_TRANSITIONS dict is defined on the class but never used here.
        # Any status can be set regardless of the current state.

        amount_approved = serializer.validated_data.get('amount_approved')
        notes = serializer.validated_data.get('notes', '')

        claim.status = new_status
        if amount_approved is not None:
            claim.amount_approved = amount_approved
        claim.save()

        ClaimStatusHistory.objects.create(
            claim=claim,
            old_status=old_status,
            new_status=new_status,
            changed_by=request.user,
            notes=notes,
        )

        return Response(
            {"detail": f"Claim status updated to {new_status}.", "claim_id": claim.id},
            status=status.HTTP_200_OK,
        )


class MyClainsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # BUG: Typo in class name 'MyClainsView' (should be 'MyClaimsView')
        # BUG: No pagination here either
        claims = Claim.objects.filter(submitted_by=request.user)
        serializer = ClaimListSerializer(claims, many=True)
        return Response(serializer.data)


class ClaimStatusHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        claim = get_object_or_404(Claim, pk=pk)
        history = claim.status_history.all()
        from .serializers import ClaimStatusHistorySerializer
        serializer = ClaimStatusHistorySerializer(history, many=True)
        return Response(serializer.data)
