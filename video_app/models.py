from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()

class MeetingRoom(models.Model):
    id = models.BigAutoField(primary_key=True)
    room_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_meetings')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.title} (Host: {self.host.email})"
    
    def pending_requests(self):
        return self.join_requests.filter(status='pending')

class MeetingParticipant(models.Model):
    id = models.BigAutoField(primary_key=True)
    
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    meeting = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    joined_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['meeting', 'user']
    
    def __str__(self):
        return f"{self.user.email} - {self.meeting.title} ({self.status})"

class JoinRequest(models.Model):
    id = models.BigAutoField(primary_key=True)
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    meeting = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE, related_name='join_requests')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['meeting', 'user']
    
    def __str__(self):
        return f"{self.user.email} -> {self.meeting.title}"

class ChatMessage(models.Model):
    id = models.BigAutoField(primary_key=True)
    meeting = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    message_type = models.CharField(max_length=20, default='text')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.email}: {self.content[:50]}"

class SignLanguageTranslation(models.Model):
    id = models.BigAutoField(primary_key=True)
    meeting = models.ForeignKey(MeetingRoom, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    sign_language_input = models.TextField()  # Store sign language data or video reference
    translated_text = models.TextField()
    confidence_score = models.FloatField()
    timestamp = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"Sign translation for {self.user.email}"