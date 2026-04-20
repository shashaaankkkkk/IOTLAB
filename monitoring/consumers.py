import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ECGConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'ecg_group'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from room group
    async def ecg_update(self, event):
        data = event['data']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'ecg_value': data['ecg_value'],
            'bpm': data['bpm'],
            'patient_id': data.get('patient_id'),
            'timestamp': data.get('timestamp')
        }))

    # Receive message from WebSocket (from the client JS)
    async def receive(self, text_data):
        import json
        from monitoring import serial_reader_thread
        
        try:
            data = json.loads(text_data)
            if data.get('action') == 'set_mock':
                serial_reader_thread.FORCE_MOCK = data.get('value', True)
        except Exception as e:
            print(f"Error parsing websocket message: {e}")
