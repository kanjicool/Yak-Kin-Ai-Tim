from typing import List, Dict, Any

def get_default_quick_replies() -> Dict[str, Any]:
    """Generate interactive Quick Reply items for fast NLP command triggers."""
    items = [
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🎲 สุ่ม Top 5",
                "text": "สุ่มไอติมเด็ดมาให้ 5 อันดิ"
            }
        },
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🏃‍♂️ แคลน้อย ไม่อ้วน",
                "text": "ขอไอติมแคลน้อย ไม่อ้วน คุมน้ำหนัก"
            }
        },
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🎰 กาชาปองดวงไอติม",
                "text": "หมุนตู้กาชาปองไอติม เสี่ยงดวงวันนี้"
            }
        },
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🍫 ช็อกโกแลต",
                "text": "แนะนำไอติมช็อกโกแลตเข้มข้นหน่อย"
            }
        },
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🎂 เค้ก < 500฿",
                "text": "อยากกินไอติมเค้ก งบไม่เกิน 500 บาท"
            }
        },
        {
            "type": "action",
            "action": {
                "type": "message",
                "label": "🏷️ โปรโมชั่นเด็ด",
                "text": "มีโปรโมชั่นอะไรบ้างตอนนี้"
            }
        }
    ]
    return {"items": items}

def get_welcome_flex_message() -> Dict[str, Any]:
    """
    Generate interactive Welcome Carousel featuring:
    1. 🔥 Promotional Flash Deal & Secret Coupon Banner
    2. 🍦 AI Feature Guide & One-Click Starters
    """
    
    # Bubble 1: Promotional Flash Deal Banner
    promo_bubble = {
        "type": "bubble",
        "size": "kilo",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#DC2626",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "🔥 FLASH DEAL & PROMOTION",
                    "color": "#FEE2E2",
                    "size": "xxs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": "โปรโมชั่นเด็ดประจำสัปดาห์ ✨",
                    "color": "#FFFFFF",
                    "size": "sm",
                    "weight": "bold"
                }
            ]
        },
        "hero": {
            "type": "image",
            "url": "https://cdn.swensens1112.com/public/images/products/SW/Aug26/111001183_MiniQuartDuoBuy2For299.png",
            "size": "full",
            "aspectRatio": "16:9",
            "aspectMode": "cover"
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "[Duo Set สุดคุ้ม] ซื้อ 2 มินิควอท เพียง 299.-",
                    "weight": "bold",
                    "size": "sm",
                    "color": "#1F2937",
                    "wrap": True
                },
                {
                    "type": "text",
                    "text": "ปกติ 478.- ประหยัดทันที 179 บาท! (คละรสได้)",
                    "size": "xs",
                    "color": "#DC2626",
                    "weight": "bold",
                    "margin": "xs"
                },
                {
                    "type": "box",
                    "layout": "horizontal",
                    "backgroundColor": "#FEF3C7",
                    "cornerRadius": "md",
                    "paddingAll": "sm",
                    "margin": "md",
                    "contents": [
                        {
                            "type": "text",
                            "text": "🎟️ โค้ดลับผู้ใช้ใหม่: SW-SWEET50 (ลด 50฿)",
                            "size": "xxs",
                            "color": "#92400E",
                            "weight": "bold",
                            "align": "center"
                        }
                    ]
                }
            ]
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "box",
                    "layout": "horizontal",
                    "spacing": "sm",
                    "contents": [
                        {
                            "type": "button",
                            "style": "primary",
                            "color": "#DC2626",
                            "height": "sm",
                            "flex": 1,
                            "action": {
                                "type": "uri",
                                "label": "📞 โทรสั่ง 1112",
                                "uri": "tel:1112"
                            }
                        },
                        {
                            "type": "button",
                            "style": "secondary",
                            "height": "sm",
                            "flex": 1,
                            "action": {
                                "type": "message",
                                "label": "🏷️ โปรทั้งหมด",
                                "text": "มีโปรโมชั่นอะไรบ้างตอนนี้"
                            }
                        }
                    ]
                }
            ]
        }
    }

    # Bubble 2: AI Feature Guide
    guide_bubble = {
        "type": "bubble",
        "size": "kilo",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#7C3AED",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "🍦 SWENSEN'S AI ASSISTANT",
                    "color": "#DDD6FE",
                    "size": "xxs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": "ยินดีต้อนรับสู่ น้องสคูป 🍨",
                    "color": "#FFFFFF",
                    "size": "sm",
                    "weight": "bold"
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "💡 ตัวอย่างคำสั่งที่พิมพ์สั่ง AI ได้เลย:",
                    "weight": "bold",
                    "size": "xs"
                },
                {
                    "type": "text",
                    "text": "• \"อยากกินไอติมเค้ก ไม่เกิน 500 บาท\"\n• \"ขอไอติมแคลน้อย ไม่อ้วน 🏃‍♂️\"\n• \"หมุนกาชาปอง เสี่ยงดวงไอติม 🎰\"\n• \"อกหัก กินอะไรดี / คลายร้อน 💖\"\n• \"สุ่มไอติมช็อกโกแลตมา 5 อย่าง\"",
                    "size": "xxs",
                    "color": "#4B5563",
                    "wrap": True
                },
                {
                    "type": "separator",
                    "margin": "xs"
                },
                {
                    "type": "text",
                    "text": "✨ ทุกเมนูมีคำนวณแคลอรี่ (kcal) พร้อมวิธีเบิร์นน่ารักๆ ทานได้ไม่ต้องรู้สึกผิด! 💖",
                    "size": "xxs",
                    "color": "#166534",
                    "weight": "bold",
                    "wrap": True
                }
            ]
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "paddingAll": "md",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": "#7C3AED",
                    "height": "sm",
                    "action": {
                        "type": "message",
                        "label": "🎲 สุ่มไอติม Top 5 เลย!",
                        "text": "สุ่มไอติมเด็ดมาให้ 5 อันดิ"
                    }
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {
                        "type": "message",
                        "label": "🎰 หมุนตู้กาชาปองไอติม",
                        "text": "หมุนกาชาปองไอติม"
                    }
                }
            ]
        }
    }

    return {
        "type": "flex",
        "altText": "🔥 ยินดีต้อนรับสู่ Swensen's AI Bot พร้อมโปรโมชั่นเด็ดประจำสัปดาห์ 🍦",
        "contents": {
            "type": "carousel",
            "contents": [promo_bubble, guide_bubble]
        }
    }
