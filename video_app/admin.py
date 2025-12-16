from django.contrib import admin
from .models import MeetingRoom, MeetingParticipant, JoinRequest, ChatMessage, SignLanguageTranslation

@admin.register(MeetingRoom)
class MeetingRoomAdmin(admin.ModelAdmin):
    list_display = ('room_id', 'title', 'host', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('room_id', 'title', 'host__email')

@admin.register(MeetingParticipant)
class MeetingParticipantAdmin(admin.ModelAdmin):
    list_display = ('user', 'meeting', 'status', 'joined_at')
    list_filter = ('status',)
    search_fields = ('user__email', 'meeting__title')

@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'meeting', 'status', 'requested_at')
    list_filter = ('status', 'requested_at')
    search_fields = ('user__email', 'meeting__title')

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'meeting', 'content', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('user__email', 'content')

@admin.register(SignLanguageTranslation)
class SignLanguageTranslationAdmin(admin.ModelAdmin):
    list_display = ('user', 'meeting', 'confidence_score', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('user__email', 'translated_text')