from typing import List, Dict, Any
from data.models import Product, Top5Result
from recommender.nutrition import nutrition_engine

def create_product_bubble(product: Product, query_text: str = "", base_url: str = "") -> Dict[str, Any]:
    """Create an ultra-premium LINE Flex Message Bubble with Calorie, Burn Tip, and Checkout Mockup."""
    
    # Category color styling
    cat_colors = {
        "Highlight & Promotion": "#E21C23",
        "Cake": "#D97706",
        "Sundae": "#DB2777",
        "Quart": "#2563EB",
        "Mini Quart": "#0284C7",
        "Bingsu": "#059669",
        "Smoothie": "#7C3AED",
        "Scoop": "#EA580C"
    }
    badge_color = cat_colors.get(product.category_en, "#E21C23")

    # Nutrition Info (Calories + Burn Tip)
    nutrition = nutrition_engine.get_nutrition_info(product)

    # Shorten description safely for mobile UI
    desc = product.description if product.description else product.name_en
    if len(desc) > 65:
        desc = desc[:62] + "..."

    # Flavor / Taste chips
    tags = product.flavors[:2] + product.taste_tags[:1]
    tags_contents = []
    for tag in tags:
        tags_contents.append({
            "type": "box",
            "layout": "horizontal",
            "contents": [
                {
                    "type": "text",
                    "text": f"• {tag}",
                    "size": "xxs",
                    "color": "#4B5563",
                    "flex": 0
                }
            ],
            "backgroundColor": "#F3F4F6",
            "cornerRadius": "sm",
            "paddingAll": "xs",
            "margin": "xs"
        })

    # Checkout Mockup URL
    from config import settings
    base = base_url or getattr(settings, "APP_BASE_URL", "http://localhost:5000")
    checkout_url = f"{base}/checkout/{product.id}"
    official_website_url = "https://www.swensens1112.com/th"

    bubble = {
        "type": "bubble",
        "size": "kilo",
        "hero": {
            "type": "image",
            "url": product.image_url,
            "size": "full",
            "aspectRatio": "4:3",
            "aspectMode": "cover",
            "action": {
                "type": "uri",
                "label": "ดูรูปภาพ",
                "uri": product.image_url
            }
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "paddingAll": "md",
            "contents": [
                # Category Badge & Price Row
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {
                            "type": "box",
                            "layout": "horizontal",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": product.category_th[:15],
                                    "size": "xxs",
                                    "color": "#FFFFFF",
                                    "weight": "bold"
                                }
                            ],
                            "backgroundColor": badge_color,
                            "cornerRadius": "md",
                            "paddingStart": "sm",
                            "paddingEnd": "sm",
                            "paddingTop": "xs",
                            "paddingBottom": "xs",
                            "flex": 0
                        },
                        {
                            "type": "box",
                            "layout": "horizontal",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": nutrition["calorie_tag"],
                                    "size": "xxs",
                                    "color": "#EA580C",
                                    "weight": "bold"
                                }
                            ],
                            "backgroundColor": "#FFF7ED",
                            "cornerRadius": "md",
                            "paddingStart": "sm",
                            "paddingEnd": "sm",
                            "paddingTop": "xs",
                            "paddingBottom": "xs",
                            "margin": "sm",
                            "flex": 0
                        },
                        {
                            "type": "text",
                            "text": f"฿{int(product.price):,}" if product.price.is_integer() else f"฿{product.price:,.2f}",
                            "size": "lg",
                            "color": "#E21C23",
                            "weight": "bold",
                            "align": "end",
                            "flex": 1
                        }
                    ]
                },
                # Product Thai Name
                {
                    "type": "text",
                    "text": product.name_th,
                    "weight": "bold",
                    "size": "sm",
                    "margin": "md",
                    "wrap": True,
                    "maxLines": 2
                },
                # Product English Name
                {
                    "type": "text",
                    "text": product.name_en,
                    "size": "xxs",
                    "color": "#9CA3AF",
                    "margin": "xs",
                    "wrap": True,
                    "maxLines": 1
                },
                # Description
                {
                    "type": "text",
                    "text": desc,
                    "size": "xs",
                    "color": "#4B5563",
                    "margin": "sm",
                    "wrap": True,
                    "maxLines": 2
                },
                # Flavor Chips
                {
                    "type": "box",
                    "layout": "horizontal",
                    "margin": "sm",
                    "contents": tags_contents if tags_contents else [
                        {
                            "type": "text",
                            "text": "⭐ ไอศกรีมยอดนิยม",
                            "size": "xxs",
                            "color": "#6B7280"
                        }
                    ]
                },
                # Burn Activity Tip (Guilt-Free Helper)
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#F0FDF4",
                    "cornerRadius": "md",
                    "paddingAll": "sm",
                    "margin": "md",
                    "contents": [
                        {
                            "type": "text",
                            "text": f"🏃 {nutrition['burn_tip']}",
                            "size": "xxs",
                            "color": "#166534",
                            "wrap": True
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
                            "color": "#E21C23",
                            "height": "sm",
                            "flex": 1,
                            "action": {
                                "type": "uri",
                                "label": "🛒 สั่งเลย",
                                "uri": checkout_url
                            }
                        },
                        {
                            "type": "button",
                            "style": "secondary",
                            "height": "sm",
                            "flex": 1,
                            "action": {
                                "type": "uri",
                                "label": "🌐 เว็บไซต์",
                                "uri": official_website_url
                            }
                        }
                    ]
                },
                {
                    "type": "button",
                    "style": "link",
                    "color": "#2563EB",
                    "height": "sm",
                    "action": {
                        "type": "postback",
                        "label": "🔍 หาเมนูที่คล้ายกัน",
                        "data": f"action=find_similar&product_id={product.id}&name={product.name_th[:30]}",
                        "displayText": f"🔍 หาเมนูที่คล้ายกับ '{product.name_th}'"
                    }
                }
            ]
        }
    }
    return bubble

def build_top5_carousel_flex(result: Top5Result, query_text: str = "", base_url: str = "") -> Dict[str, Any]:
    """Generate complete LINE Flex Message Carousel payload containing Top 5 items with calories."""
    bubbles = [create_product_bubble(p, query_text=query_text, base_url=base_url) for p in result.products]

    return {
        "type": "flex",
        "altText": f"🍦 ไอติม Swensen's แนะนำ 5 อันดับ ({result.applied_filter_desc})",
        "contents": {
            "type": "carousel",
            "contents": bubbles
        }
    }

def build_gachapon_flex(gacha_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate charming Gachapon Fortune & Lucky Ice Cream Flex Message."""
    product = gacha_data["product"]
    nutrition = gacha_data["nutrition"]

    bubble = {
        "type": "bubble",
        "size": "kilo",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#7C3AED",
            "paddingAll": "lg",
            "contents": [
                {
                    "type": "text",
                    "text": "🎰 GACHAPON & DAILY FORTUNE",
                    "color": "#DDD6FE",
                    "size": "xxs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": "ไอติมนำโชคประจำวันของคุณ ✨",
                    "color": "#FFFFFF",
                    "size": "md",
                    "weight": "bold",
                    "margin": "xs"
                },
                {
                    "type": "text",
                    "text": gacha_data["luck_level"],
                    "color": "#FDE047",
                    "size": "xs",
                    "weight": "bold",
                    "margin": "xs"
                }
            ]
        },
        "hero": {
            "type": "image",
            "url": product.image_url,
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
                    "text": f"🎉 {product.name_th}",
                    "weight": "bold",
                    "size": "md",
                    "color": "#1F2937",
                    "wrap": True
                },
                {
                    "type": "text",
                    "text": f"฿{int(product.price):,} • {nutrition['calorie_tag']}",
                    "size": "xs",
                    "color": "#E21C23",
                    "weight": "bold",
                    "margin": "xs"
                },
                {
                    "type": "separator",
                    "margin": "md"
                },
                # Fortune Predictions
                {
                    "type": "box",
                    "layout": "vertical",
                    "margin": "md",
                    "spacing": "xs",
                    "contents": [
                        {
                            "type": "text",
                            "text": f"💖 ความรัก: {gacha_data['love_fortune']}",
                            "size": "xxs",
                            "color": "#DB2777",
                            "wrap": True
                        },
                        {
                            "type": "text",
                            "text": f"💼 การงาน/การเรียน: {gacha_data['work_fortune']}",
                            "size": "xxs",
                            "color": "#2563EB",
                            "wrap": True
                        },
                        {
                            "type": "text",
                            "text": f"🌟 เคล็ดลับ: {gacha_data['blessing']}",
                            "size": "xxs",
                            "color": "#059669",
                            "wrap": True
                        }
                    ]
                },
                # Lucky Promo Code Box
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
                            "text": f"🎟️ โค้ดลับนำโชค: {gacha_data['lucky_code']}",
                            "size": "xs",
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
                    "type": "button",
                    "style": "primary",
                    "color": "#7C3AED",
                    "height": "sm",
                    "action": {
                        "type": "postback",
                        "label": "🎰 หมุนกาชาปองใหม่อีกรอบ",
                        "data": "action=gachapon",
                        "displayText": "🎰 หมุนตู้กาชาปองไอติม"
                    }
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {
                        "type": "uri",
                        "label": "🍨 สั่งไอติมนำโชคถ้วยนี้",
                        "uri": "https://www.swensens1112.com/th"
                    }
                }
            ]
        }
    }

    return {
        "type": "flex",
        "altText": f"🎰 ผลทำนายดวงไอติมนำโชค: {product.name_th}",
        "contents": bubble
    }
