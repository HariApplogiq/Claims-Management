from django.db import models
from django.contrib.auth.models import User


class Claim(models.Model):
    CLAIM_TYPES = [
        ('HEALTH', 'Health Insurance'),
        ('VEHICLE', 'Vehicle Insurance'),
        ('PROPERTY', 'Property Insurance'),
        ('LIFE', 'Life Insurance'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    claim_number = models.CharField(max_length=20, unique=True)
    policy_number = models.CharField(max_length=20)
    claimant_name = models.CharField(max_length=100)
    claim_type = models.CharField(max_length=20, choices=CLAIM_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    amount_claimed = models.DecimalField(max_digits=12, decimal_places=2)
    amount_approved = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='claims')

    def __str__(self):
        return f"{self.claim_number} - {self.claimant_name}"

    class Meta:
        ordering = ['-created_at']
        # BUG: Missing unique_together = [('policy_number', 'claim_type', 'submitted_by')]
        # BUG: Missing db_index=True on 'status' and 'policy_number' fields


class ClaimDocument(models.Model):
    DOCUMENT_TYPES = [
        ('POLICY', 'Policy Document'),
        ('MEDICAL', 'Medical Report'),
        ('INVOICE', 'Invoice'),
        ('POLICE_REPORT', 'Police Report'),
        ('OTHER', 'Other'),
    ]

    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    file_path = models.CharField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.claim.claim_number} - {self.document_type}"


class ClaimStatusHistory(models.Model):
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.claim.claim_number}: {self.old_status} → {self.new_status}"

    class Meta:
        ordering = ['-changed_at']
        verbose_name_plural = 'Claim Status Histories'
