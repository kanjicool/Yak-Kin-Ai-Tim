import os
import sys
import json
import requests
from PIL import Image, ImageDraw, ImageFont
from config.settings import LINE_CHANNEL_ACCESS_TOKEN

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

def create_rich_menu_image(output_path="rich_menu.png"):
    """Generate a high-resolution 2500x1686 6-tile Swensen's Rich Menu image."""
    width, height = 2500, 1686
    img = Image.new("RGB", (width, height), color="#881337")
    draw = ImageDraw.Draw(img)

    # Gradient-like top banner
    draw.rectangle([0, 0, width, height], fill="#B91C1C")
    draw.rectangle([0, height // 2, width, height], fill="#991B1B")

    # Font setup (using default or truetype if available)
    try:
        # Try Windows standard Thai font
        title_font = ImageFont.truetype("tahoma.ttf", 64)
        sub_font = ImageFont.truetype("tahoma.ttf", 36)
        emoji_font = ImageFont.truetype("seguisym.ttf", 90)
    except Exception:
        title_font = ImageFont.load_default()
        sub_font = ImageFont.load_default()
        emoji_font = ImageFont.load_default()

    # 6 Grid Tiles Definition
    tiles = [
        # Row 1
        {"x": 20, "y": 20, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "🎲", "title": "สุ่มไอติม Top 5", "sub": "เลือกไม่ถูกให้น้องสคูปจัดให้", "tcolor": "#E21C23"},
        {"x": 850, "y": 20, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "🏃", "title": "แคลน้อย ไม่อ้วน", "sub": "สายสุขภาพ & คุมน้ำหนัก", "tcolor": "#166534"},
        {"x": 1680, "y": 20, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "🎰", "title": "กาชาปองดวง", "sub": "เสี่ยงดวงไอติมนำโชควันนี้", "tcolor": "#7C3AED"},
        # Row 2
        {"x": 20, "y": 860, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "🏷️", "title": "โปรโมชั่นเด็ด", "sub": "ดีล 1 แถม 1 & เซ็ตสุดคุ้ม", "tcolor": "#DC2626"},
        {"x": 850, "y": 860, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "🎂", "title": "เค้กไอศกรีม", "sub": "เค้กวันเกิด & ปาร์ตี้", "tcolor": "#D97706"},
        {"x": 1680, "y": 860, "w": 800, "h": 800, "bg": "#FFFFFF", "icon": "💡", "title": "แนะนำฟีเจอร์", "sub": "ตัวอย่างคำสั่ง & วิธีใช้", "tcolor": "#2563EB"},
    ]

    for t in tiles:
        # Draw rounded card
        draw.rounded_rectangle(
            [t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]],
            radius=30,
            fill=t["bg"],
            outline="#FEE2E2",
            width=6
        )
        
        # Center coordinates
        cx = t["x"] + t["w"] // 2
        
        # Draw Icon / Emoji
        draw.text((cx, t["y"] + 220), t["icon"], fill=t["tcolor"], font=emoji_font, anchor="mm")
        
        # Draw Title
        draw.text((cx, t["y"] + 460), t["title"], fill=t["tcolor"], font=title_font, anchor="mm")
        
        # Draw Subtitle
        draw.text((cx, t["y"] + 560), t["sub"], fill="#64748B", font=sub_font, anchor="mm")

    img.save(output_path, "PNG")
    print(f"✅ Generated Rich Menu Image: {output_path} ({width}x{height})")
    return output_path

def setup_line_rich_menu():
    """Upload and activate Rich Menu for all users via LINE Messaging API."""
    token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", LINE_CHANNEL_ACCESS_TOKEN)
    if not token or token.startswith("mock_"):
        print("❌ LINE_CHANNEL_ACCESS_TOKEN is missing or mock. Please check your .env file.")
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 1. Create Image
    image_path = create_rich_menu_image("rich_menu.png")

    # 2. Define Rich Menu Structure
    rich_menu_data = {
        "size": {"width": 2500, "height": 1686},
        "selected": True,
        "name": "Swensens_Main_RichMenu_2.0",
        "chatBarText": "🍦 เมนูลัดไอติม",
        "areas": [
            # 1. สุ่มไอติม Top 5
            {
                "bounds": {"x": 0, "y": 0, "width": 833, "height": 843},
                "action": {"type": "message", "text": "สุ่มไอติมเด็ดมาให้ 5 อันดิ"}
            },
            # 2. แคลน้อย ไม่อ้วน
            {
                "bounds": {"x": 833, "y": 0, "width": 834, "height": 843},
                "action": {"type": "message", "text": "ขอไอติมแคลน้อย ไม่อ้วน คุมน้ำหนัก"}
            },
            # 3. กาชาปองดวง
            {
                "bounds": {"x": 1667, "y": 0, "width": 833, "height": 843},
                "action": {"type": "message", "text": "หมุนตู้กาชาปองไอติม เสี่ยงดวงวันนี้"}
            },
            # 4. โปรโมชั่นเด็ด
            {
                "bounds": {"x": 0, "y": 843, "width": 833, "height": 843},
                "action": {"type": "message", "text": "มีโปรโมชั่นอะไรบ้างตอนนี้"}
            },
            # 5. เค้กไอศกรีม
            {
                "bounds": {"x": 833, "y": 843, "width": 834, "height": 843},
                "action": {"type": "message", "text": "อยากกินไอติมเค้ก งบไม่เกิน 500 บาท"}
            },
            # 6. แนะนำฟีเจอร์ AI
            {
                "bounds": {"x": 1667, "y": 843, "width": 833, "height": 843},
                "action": {"type": "message", "text": "สวัสดีครับ ทำอะไรได้บ้าง"}
            }
        ]
    }

    print("\n1. Creating Rich Menu object on LINE Platform...")
    create_res = requests.post("https://api.line.me/v2/bot/richmenu", headers=headers, json=rich_menu_data)
    if create_res.status_code != 200:
        print(f"❌ Failed to create Rich Menu: {create_res.status_code} - {create_res.text}")
        return

    rich_menu_id = create_res.json().get("richMenuId")
    print(f"✅ Created Rich Menu ID: {rich_menu_id}")

    # 3. Upload Image
    print("\n2. Uploading Rich Menu image...")
    upload_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "image/png"
    }
    with open(image_path, "rb") as f:
        upload_res = requests.post(
            f"https://api-data.line.me/v2/bot/richmenu/{rich_menu_id}/content",
            headers=upload_headers,
            data=f
        )
    if upload_res.status_code != 200:
        print(f"❌ Failed to upload image: {upload_res.status_code} - {upload_res.text}")
        return
    print("✅ Image uploaded successfully.")

    # 4. Set as Default Rich Menu for All Users
    print("\n3. Setting as Default Rich Menu for all users...")
    set_res = requests.post(f"https://api.line.me/v2/bot/user/all/richmenu/{rich_menu_id}", headers=headers)
    if set_res.status_code != 200:
        print(f"❌ Failed to set default Rich Menu: {set_res.status_code} - {set_res.text}")
        return

    print("=" * 65)
    print("🎉 SUCCESS! Swensen's Rich Menu is now ACTIVE for all users!")
    print(f"Rich Menu ID: {rich_menu_id}")
    print("When users open the chat, the Rich Menu will appear at the bottom.")
    print("=" * 65)

if __name__ == "__main__":
    setup_line_rich_menu()
