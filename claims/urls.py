from django.urls import path
from .views import (
    ClaimListCreateView,
    ClaimDetailView,
    UpdateClaimStatusView,
    MyClainsView,
    ClaimStatusHistoryView,
)

urlpatterns = [
    path('claims/', ClaimListCreateView.as_view(), name='claim-list-create'),
    path('claims/my/', MyClainsView.as_view(), name='my-claims'),
    path('claims/<int:pk>/', ClaimDetailView.as_view(), name='claim-detail'),
    path('claims/<int:pk>/status/', UpdateClaimStatusView.as_view(), name='update-claim-status'),
    path('claims/<int:pk>/history/', ClaimStatusHistoryView.as_view(), name='claim-history'),
]
