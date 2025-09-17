#!/bin/bash

echo "🚀 Setting up Creative MVP with new session..."

# Go to project directory
cd /opt/creative-mvp

# Update .env with new session
cat > .env << 'EOF'
TELEGRAM_API_ID=28008814
TELEGRAM_API_HASH=34d4bdb7e7195a76a4fa339f1a6570d7
TELEGRAM_SESSION=1ApWapzMBu0efa-JyN2Q9IoxiExEKTHWQ_7NsSoK5EE9wwYZsyLi50npUhlbYdaQPj8X-vSNX_abjdLbydsCAu4erZ13HPpSSr0qHpd8aAohDd63Ji5iw3aSZjIRTPXme4ytDMuJWiNOq_afABWZwPHN5AHezb3g31VDBFwHciinLtOKnoVYv6yZgyM2wZoUGnptWfnydCg0Dw17d4jWOMIcgaqm1HZ24snWSdBaHE-Hgmks8NayA19Vn0NHoyJvivsKvNqnqKAczBTenLRPyX0JKtRFSkPzWYFBSD08DT49y90KIOCHNV4gvMIdW0qQGBdji--RRqjV0fAUgYo6631qREyDLMa=
FAL_KEY=c4d53f4d-5c0f-43be-a053-4ddf7c9a4290:9d63bf23a83054c728b9b14d077370f0
DEMO_MODE=0
EOF

# Download updated server
wget https://raw.githubusercontent.com/Majjkin/telegram-real-data-server/main/vps_server_updated.py -O vps_server.py

# Install dependencies
pip3 install -r requirements.txt

# Start server
echo "🎉 Starting server..."
python3 vps_server.py
