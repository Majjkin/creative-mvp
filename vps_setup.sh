#!/bin/bash

echo "🚀 Setting up Creative MVP on VPS..."

# Update system
echo "📦 Updating system..."
yum update -y

# Install Python and dependencies
echo "🐍 Installing Python and dependencies..."
yum install -y python3 python3-pip git nano wget curl

# Create project directory
echo "📁 Creating project directory..."
mkdir -p /opt/creative-mvp
cd /opt/creative-mvp

# Create requirements.txt
echo "📝 Creating requirements.txt..."
cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
telethon
python-dotenv
Pillow==10.1.0
requests
fal-client
EOF

# Create vps_server.py
echo "📝 Creating vps_server.py..."
cat > vps_server.py << 'EOF'
import os
import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import io
import time
from telethon import TelegramClient
from telethon.tl.types import MessageMediaPhoto
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Creative MVP Server")

# Telegram configuration
API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')
SESSION_STRING = os.getenv('TELEGRAM_SESSION')

# Working channels for MVP
WORKING_CHANNELS = {
    "fashion": [
        "rogov24",
        "burimovasasha", 
        "zarina_brand"
    ]
}

class FeedItem(BaseModel):
    id: str
    channel: str
    text: str
    media_url: Optional[str] = None
    views: int
    date: str

class TelegramClient:
    def __init__(self):
        self.client = None
        self.connection_attempted = False
        self.cache = {}
        self.cache_timeout = 300
        
    async def connect(self):
        if self.connection_attempted:
            return self.client is not None
            
        if not API_ID or not API_HASH or not SESSION_STRING:
            logger.warning("Missing Telegram credentials")
            return False
            
        try:
            self.client = TelegramClient('session', API_ID, API_HASH)
            await self.client.start()
            self.connection_attempted = True
            logger.info("Connected to Telegram successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Telegram: {e}")
            self.connection_attempted = True
            return False
    
    async def get_channel_posts(self, category: str, limit: int = 6) -> List[FeedItem]:
        # Check cache first
        cache_key = f"{category}_{limit}"
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if time.time() - timestamp < self.cache_timeout:
                logger.info(f"Returning cached data for {category}")
                return cached_data
        
        if not await self.connect():
            logger.warning("Telegram not connected, returning demo data")
            return self._get_demo_data(category, limit)
        
        try:
            posts = []
            channels = WORKING_CHANNELS.get(category, [])
            
            for channel_username in channels:
                try:
                    # Get channel entity
                    channel = await self.client.get_entity(channel_username)
                    
                    # Get messages
                    message_count = 0
                    async for message in self.client.iter_messages(channel, limit=limit*5):
                        if message_count >= limit:
                            break
                            
                        if message.views and message.views >= 500:
                            # Check if message has photo
                            media_url = None
                            if message.media and isinstance(message.media, MessageMediaPhoto):
                                media_url = f"/photo/{channel_username}/{message.id}"
                            
                            post = FeedItem(
                                id=f"{channel_username}_{message.id}",
                                channel=channel_username,
                                text=message.text or "No text",
                                media_url=media_url,
                                views=message.views or 0,
                                date=message.date.strftime("%Y-%m-%d %H:%M")
                            )
                            posts.append(post)
                            message_count += 1
                            
                except Exception as e:
                    logger.error(f"Error fetching from {channel_username}: {e}")
                    continue
            
            # Cache the results
            self.cache[cache_key] = (posts, time.time())
            return posts
            
        except Exception as e:
            logger.error(f"Error fetching posts: {e}")
            return self._get_demo_data(category, limit)
    
    def _get_demo_data(self, category: str, limit: int) -> List[FeedItem]:
        demo_posts = [
            FeedItem(
                id="demo_1",
                channel="rogov24",
                text="Стильный образ для осени 🍂",
                media_url="/photo/rogov24/1",
                views=1500,
                date="2024-01-15 14:30"
            ),
            FeedItem(
                id="demo_2", 
                channel="burimovasasha",
                text="Новая коллекция уже в продаже! ✨",
                media_url="/photo/burimovasasha/2",
                views=2300,
                date="2024-01-15 13:45"
            ),
            FeedItem(
                id="demo_3",
                channel="zarina_brand",
                text="Как сочетать цвета в одежде 🎨",
                media_url="/photo/zarina_brand/3",
                views=1800,
                date="2024-01-15 12:20"
            )
        ]
        return demo_posts[:limit]

# Initialize Telegram client
telegram_client = TelegramClient()

@app.get("/")
async def root():
    return {"message": "Creative MVP Server is running!"}

@app.get("/api/feed/{category}")
async def get_feed(category: str, limit: int = 6):
    try:
        posts = await telegram_client.get_channel_posts(category, limit)
        return {"posts": posts}
    except Exception as e:
        logger.error(f"Error getting feed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/photo/{channel}/{message_id}")
async def get_photo(channel: str, message_id: str):
    try:
        if not await telegram_client.connect():
            # Return demo image if Telegram not connected
            demo_url = f"https://picsum.photos/400/600?random={message_id}"
            response = requests.get(demo_url)
            return StreamingResponse(io.BytesIO(response.content), media_type="image/jpeg")
        
        # Get channel entity
        channel_entity = await telegram_client.client.get_entity(channel)
        
        # Get message
        message = await telegram_client.client.get_messages(channel_entity, ids=int(message_id))
        
        if message and message.media and isinstance(message.media, MessageMediaPhoto):
            # Download photo
            photo_bytes = await telegram_client.client.download_media(message.media, file=io.BytesIO())
            return StreamingResponse(io.BytesIO(photo_bytes), media_type="image/jpeg")
        else:
            # Return demo image if no photo
            demo_url = f"https://picsum.photos/400/600?random={message_id}"
            response = requests.get(demo_url)
            return StreamingResponse(io.BytesIO(response.content), media_type="image/jpeg")
            
    except Exception as e:
        logger.error(f"Error getting photo: {e}")
        # Return demo image on error
        demo_url = f"https://picsum.photos/400/600?random={message_id}"
        response = requests.get(demo_url)
        return StreamingResponse(io.BytesIO(response.content), media_type="image/jpeg")

@app.get("/ui", response_class=HTMLResponse)
async def ui():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Creative MVP</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { text-align: center; margin-bottom: 30px; }
            .tabs { display: flex; justify-content: center; margin-bottom: 30px; }
            .tab { padding: 10px 20px; margin: 0 10px; background: #007bff; color: white; border: none; cursor: pointer; border-radius: 5px; }
            .tab.active { background: #0056b3; }
            .feed { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .post { background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .post-image { width: 100%; height: 200px; object-fit: cover; }
            .post-content { padding: 15px; }
            .post-text { margin-bottom: 10px; }
            .post-meta { font-size: 12px; color: #666; }
            .loading { text-align: center; padding: 20px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Creative MVP</h1>
                <p>Реальные посты из Telegram каналов</p>
            </div>
            
            <div class="tabs">
                <button class="tab active" onclick="loadFeed('fashion')">Fashion</button>
            </div>
            
            <div id="feed" class="feed">
                <div class="loading">Загрузка...</div>
            </div>
        </div>

        <script>
            async function loadFeed(category) {
                const feed = document.getElementById('feed');
                feed.innerHTML = '<div class="loading">Загрузка...</div>';
                
                try {
                    const response = await fetch(`/api/feed/${category}?limit=6`);
                    const data = await response.json();
                    
                    feed.innerHTML = '';
                    data.posts.forEach(post => {
                        const postDiv = document.createElement('div');
                        postDiv.className = 'post';
                        postDiv.innerHTML = `
                            <img src="${post.media_url || 'https://picsum.photos/400/200?random=' + post.id}" 
                                 class="post-image" alt="Post image">
                            <div class="post-content">
                                <div class="post-text">${post.text}</div>
                                <div class="post-meta">
                                    @${post.channel} • ${post.views} просмотров • ${post.date}
                                </div>
                            </div>
                        `;
                        feed.appendChild(postDiv);
                    });
                } catch (error) {
                    feed.innerHTML = '<div class="loading">Ошибка загрузки</div>';
                }
            }
            
            // Load fashion feed by default
            loadFeed('fashion');
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
EOF

# Create .env file
echo "📝 Creating .env file..."
cat > .env << 'EOF'
TELEGRAM_API_ID=22476530
TELEGRAM_API_HASH=0cf1fc5dc454834823191bee4df25340
TELEGRAM_SESSION=
FAL_KEY=c4d53f4d-5c0f-43be-a053-4ddf7c9a4290:9d63bf23a83054c728b9b14d077370f0
DEMO_MODE=0
EOF

# Create session creation script
echo "📝 Creating session creation script..."
cat > create_session.py << 'EOF'
import asyncio
import os
from telethon import TelegramClient
from dotenv import load_dotenv

load_dotenv()

API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')

async def create_session():
    if not API_ID or not API_HASH:
        print("❌ Missing TELEGRAM_API_ID or TELEGRAM_API_HASH in .env")
        return
    
    client = TelegramClient('session', API_ID, API_HASH)
    
    try:
        await client.start()
        print("✅ Connected to Telegram successfully!")
        
        # Get session string
        session_string = client.session.save()
        print(f"🔑 Your TELEGRAM_SESSION string: TELEGRAM_SESSION={session_string}")
        
        # Save to file
        with open('session_string.txt', 'w') as f:
            f.write(session_string)
        print("💾 Session string saved to session_string.txt")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(create_session())
EOF

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

# Create systemd service
echo "📝 Creating systemd service..."
cat > /etc/systemd/system/creative-mvp.service << 'EOF'
[Unit]
Description=Creative MVP Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/creative-mvp
ExecStart=/usr/bin/python3 vps_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

echo "✔ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Run: python3 create_session.py"
echo "2. Update .env with the session string"
echo "3. Run: python3 vps_server.py"
echo "4. Open: http://31.58.87.15:8000/ui"
echo ""
echo "For auto-start:"
echo "systemctl enable creative-mvp"
echo "systemctl start creative-mvp"
