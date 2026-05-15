from rest_framework import serializers
from .models import Claim, ClaimDocument, ClaimStatusHistory


class ClaimDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClaimDocument
        fields = ['id', 'document_type', 'file_path', 'uploaded_at']


class ClaimStatusHistorySerializer(serializers.ModelSerializer):
    changed_by = serializers.StringRelatedField()

    class Meta:
        model = ClaimStatusHistory
        fields = ['id', 'old_status', 'new_status', 'changed_by', 'changed_at', 'notes']


class ClaimSerializer(serializers.ModelSerializer):
    submitted_by = serializers.StringRelatedField(read_only=True)
    documents = ClaimDocumentSerializer(many=True, read_only=True)
    status_history = ClaimStatusHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Claim
        fields = [
            'id', 'claim_number', 'policy_number', 'claimant_name',
            'claim_type', 'status', 'amount_claimed', 'amount_approved',
            'description', 'submitted_by', 'documents', 'status_history',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['claim_number', 'status', 'amount_approved', 'submitted_by']

    def validate_amount_claimed(self, value):
        if value <= 0:
            raise serializers.ValidationError("Claimed amount must be greater than zero.")
        return value

    # BUG: No duplicate claim validation — same policy_number + claim_type
    # can be submitted multiple times by the same user without any error.
    def create(self, validated_data):
        import random
        import string
        prefix = 'FBS'
        suffix = ''.join(random.choices(string.digits, k=8))
        validated_data['claim_number'] = f"{prefix}{suffix}"
        validated_data['submitted_by'] = self.context['request'].user
        return super().create(validated_data)


class ClaimListSerializer(serializers.ModelSerializer):
    submitted_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Claim
        fields = [
            'id', 'claim_number', 'policy_number', 'claimant_name',
            'claim_type', 'status', 'amount_claimed', 'created_at',
        ]


class UpdateClaimStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Claim.STATUS_CHOICES)
    amount_approved = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True
    )
    notes = serializers.CharField(required=False, allow_blank=True)

    # BUG: No valid transition check — REJECTED → APPROVED is allowed
    def validate(self, data):
        if data['status'] == 'APPROVED' and not data.get('amount_approved'):
            raise serializers.ValidationError(
                {"amount_approved": "Approved amount is required when approving a claim."}
            )
        return data
