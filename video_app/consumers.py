import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from asgiref.sync import sync_to_async

logger = logging.getLogger(__name__)

class VideoCallConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'video_call_{self.room_name}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        logger.info(f"User {self.scope['user']} connected to room {self.room_name}")

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

        # Notify others about user leaving
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_left',
                'user_id': str(self.scope['user'].id),
            }
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data['type']

        if message_type == 'join_call':
            # Notify others about new user
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_joined',
                    'user_id': str(self.scope['user'].id),
                    'username': self.scope['user'].email,
                }
            )

        elif message_type == 'webrtc_offer':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'webrtc_offer',
                    'offer': data['offer'],
                    'from_user': str(self.scope['user'].id),
                }
            )

        elif message_type == 'webrtc_answer':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'webrtc_answer',
                    'answer': data['answer'],
                    'from_user': str(self.scope['user'].id),
                }
            )

        elif message_type == 'ice_candidate':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'ice_candidate',
                    'candidate': data['candidate'],
                    'from_user': str(self.scope['user'].id),
                }
            )

        elif message_type == 'toggle_audio':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_toggle_audio',
                    'user_id': str(self.scope['user'].id),
                    'audio_enabled': data['enabled'],
                }
            )

        elif message_type == 'toggle_video':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_toggle_video',
                    'user_id': str(self.scope['user'].id),
                    'video_enabled': data['enabled'],
                }
            )

    async def user_joined(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_joined',
            'user_id': event['user_id'],
            'username': event['username'],
        }))

    async def user_left(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_left',
            'user_id': event['user_id'],
        }))

    async def webrtc_offer(self, event):
        # Don't send the offer back to the sender
        if str(self.scope['user'].id) != event['from_user']:
            await self.send(text_data=json.dumps({
                'type': 'webrtc_offer',
                'offer': event['offer'],
                'from_user': event['from_user'],
            }))

    async def webrtc_answer(self, event):
        if str(self.scope['user'].id) != event['from_user']:
            await self.send(text_data=json.dumps({
                'type': 'webrtc_answer',
                'answer': event['answer'],
                'from_user': event['from_user'],
            }))

    async def ice_candidate(self, event):
        if str(self.scope['user'].id) != event['from_user']:
            await self.send(text_data=json.dumps({
                'type': 'ice_candidate',
                'candidate': event['candidate'],
                'from_user': event['from_user'],
            }))

    async def user_toggle_audio(self, event):
        if str(self.scope['user'].id) != event['user_id']:
            await self.send(text_data=json.dumps({
                'type': 'user_toggle_audio',
                'user_id': event['user_id'],
                'audio_enabled': event['audio_enabled'],
            }))

    async def user_toggle_video(self, event):
        if str(self.scope['user'].id) != event['user_id']:
            await self.send(text_data=json.dumps({
                'type': 'user_toggle_video',
                'user_id': event['user_id'],
                'video_enabled': event['video_enabled'],
            }))