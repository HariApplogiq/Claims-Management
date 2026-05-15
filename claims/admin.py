from django.contrib import admin
from .models import Claim, ClaimDocument, ClaimStatusHistory


class ClaimDocumentInline(admin.TabularInline):
    model = ClaimDocument
    extra = 0


class ClaimStatusHistoryInline(admin.TabularInline):
    model = ClaimStatusHistory
    extra = 0
    readonly_fields = ['old_status', 'new_status', 'changed_by', 'changed_at']


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ['claim_number', 'claimant_name', 'claim_type', 'status', 'amount_claimed', 'created_at']
    list_filter = ['status', 'claim_type']
    search_fields = ['claim_number', 'policy_number', 'claimant_name']
    inlines = [ClaimDocumentInline, ClaimStatusHistoryInline]
    readonly_fields = ['claim_number', 'created_at', 'updated_at']


@admin.register(ClaimDocument)
class ClaimDocumentAdmin(admin.ModelAdmin):
    list_display = ['claim', 'document_type', 'uploaded_at']


@admin.register(ClaimStatusHistory)
class ClaimStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['claim', 'old_status', 'new_status', 'changed_by', 'changed_at']
    readonly_fields = ['claim', 'old_status', 'new_status', 'changed_by', 'changed_at']
