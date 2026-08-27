import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import json
import time
import logging
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify, render_template
from config import settings
from config.settings import LINE_CHANNEL_SECRET, LINE_CHANNEL_ACCESS_TOKEN
from data.database import db
from nlp.bert_engine import bert_engine
from nlp.intent_classifier import classifier
from recommender.recommender import recommender
from recommender.nutrition import nutrition_engine
from line_bot.webhook_handler import webhook_handler, generate_conversational_text
from line_bot.flex_carousel import build_top5_carousel_flex

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder="../templates", static_folder="../static")

# Pre-warm BERT index on server startup
@app.before_request
def initialize_engine():
    # Dynamically capture current tunnel host (e.g. https://xxx.trycloudflare.com)
    proto = request.headers.get("X-Forwarded-Proto", request.scheme)
    host = request.headers.get("X-Forwarded-Host", request.host)
    if host:
        settings.APP_BASE_URL = f"{proto}://{host}"

    if not getattr(app, "_initialized", False):
        logger.info("Pre-warming Swensen's BERT Embeddings and SQLite Database...")
        db.init_db()
        bert_engine.build_or_load_index()
        app._initialized = True

@app.route("/", methods=["GET"])
def index():
    """Health check and API overview."""
    total_products = len(db.get_all_products())
    return jsonify({
        "project": "yak kin ai-tim (อยากกินไอติม)",
        "status": "online",
        "total_catalog_products": total_products,
        "bert_model": bert_engine.model_name,
        "endpoints": {
            "health": "GET /health",
            "search_api": "POST /api/search (json: {'query': '...', 'session_id': '...'})",
            "top5_api": "GET /api/top5?query=...",
            "checkout_mockup": "GET /checkout/<product_id>",
            "line_webhook": "POST /webhook/line (or /callback)"
        }
    })

@app.route("/health", methods=["GET"])
def health_check():
    """Kubernetes / Load Balancer Health Endpoint."""
    return jsonify({"status": "healthy", "timestamp": time.time()})

@app.route("/checkout/<int:product_id>", methods=["GET"])
@app.route("/order/<int:product_id>", methods=["GET"])
def checkout_page(product_id: int):
    """Render the ultra-realistic Mock Swensen's 1112 Delivery checkout page."""
    products = db.get_all_products()
    product = next((p for p in products if p.id == product_id), None)
    if not product and products:
        product = products[0]
    
    nutrition = nutrition_engine.get_nutrition_info(product) if product else {"calories": 250, "burn_tip": "เดิน 25 นาที"}
    return render_template("checkout.html", product=product, nutrition=nutrition)

@app.route("/api/search", methods=["POST"])
def api_search():
    """
    Search & Recommendation API for Swensen's Ice Cream.
    Payload: {"query": "อยากกินไอติมเค้ก ไม่เกิน 500 บาท", "session_id": "optional_user_id"}
    """
    start_time = time.time()
    payload = request.get_json(force=True, silent=True) or {}
    query = payload.get("query", "").strip()
    session_id = payload.get("session_id", "web_client")

    if not query:
        return jsonify({"error": "Query string is required"}), 400

    # 1. NLP Processing
    nlp_result = classifier.classify(query)

    # 2. Recommender
    top5_result = recommender.recommend(nlp_result, session_id=session_id)

    # 3. Conversational Message & Flex Message
    chat_text = generate_conversational_text(nlp_result, top5_result)
    flex_msg = build_top5_carousel_flex(top5_result, query_text=query)

    elapsed_ms = (time.time() - start_time) * 1000.0

    return jsonify({
        "query": query,
        "elapsed_ms": round(elapsed_ms, 2),
        "conversational_message": chat_text,
        "nlp": {
            "intent": nlp_result.intent,
            "confidence": nlp_result.confidence,
            "entities": nlp_result.entities.model_dump()
        },
        "recommendations": {
            "applied_filter": top5_result.applied_filter_desc,
            "total_candidates": top5_result.total_candidates,
            "items": [p.model_dump() for p in top5_result.products]
        },
        "flex_carousel_message": flex_msg
    })

@app.route("/api/top5", methods=["GET"])
def api_top5():
    """Quick GET endpoint for testing."""
    query = request.args.get("query", "สุ่มไอติม 5 อัน")
    session_id = request.args.get("session_id", "guest_user")
    
    nlp_result = classifier.classify(query)
    top5_result = recommender.recommend(nlp_result, session_id=session_id)
    flex_msg = build_top5_carousel_flex(top5_result, query_text=query)

    return jsonify({
        "query": query,
        "filter": top5_result.applied_filter_desc,
        "items": [p.model_dump() for p in top5_result.products],
        "flex_message": flex_msg
    })

@app.route("/webhook/line", methods=["GET", "POST"])
@app.route("/callback", methods=["GET", "POST"])
def line_webhook():
    """Official LINE Messaging API Webhook Endpoint."""
    if request.method == "GET":
        return jsonify({"status": "ok", "message": "LINE Webhook endpoint is active"}), 200

    try:
        data = request.get_json(force=True, silent=True)
        if data is None:
            body = request.get_data(as_text=True)
            data = json.loads(body) if body else {}

        events = data.get("events", []) if isinstance(data, dict) else []
        responses = []

        for event in events:
            event_type = event.get("type")
            source = event.get("source", {})
            user_id = source.get("userId", "anonymous_user")
            reply_token = event.get("replyToken")

            response_flex = None
            if event_type == "message":
                msg = event.get("message", {})
                msg_type = msg.get("type", "text")
                if msg_type == "text":
                    user_text = msg.get("text", "")
                    logger.info(f">> [LINE Inbound] User: {user_id} | Message: '{user_text}'")
                    response_flex = webhook_handler.handle_text_message(user_text, user_id=user_id)
                else:
                    # Sticker, image, or location message -> Send Welcome & Recommendation Guide
                    logger.info(f">> [LINE Inbound] User: {user_id} sent non-text ({msg_type}) -> Sending Welcome Guide")
                    response_flex = webhook_handler.handle_text_message("สวัสดี", user_id=user_id)

            elif event_type == "follow":
                # User added bot or opened/unblocked chat
                logger.info(f">> [LINE Follow Event] User: {user_id} added/opened bot -> Sending Welcome Tour")
                response_flex = webhook_handler.handle_text_message("สวัสดี", user_id=user_id)

            elif event_type == "postback":
                postback_data = event.get("postback", {}).get("data", "")
                logger.info(f">> [LINE Postback] User: {user_id} | Data: '{postback_data}'")
                response_flex = webhook_handler.handle_postback(postback_data, user_id=user_id)

            if response_flex:
                if isinstance(response_flex, list):
                    responses.extend(response_flex)
                else:
                    responses.append(response_flex)
                # Ignore LINE's verification dummy tokens (00000000000000000000000000000000 or ffffffffffffffffffffffffffffffff)
                if reply_token and not reply_token.startswith("000000000000") and not reply_token.startswith("ffffffffffff"):
                    ok = webhook_handler.send_line_reply(reply_token, response_flex)
                    logger.info(f">> [LINE Reply] Dispatched Flex Message (Success={ok})")

        return jsonify({"status": "ok", "processed_events": len(events), "responses": responses}), 200

    except Exception as e:
        logger.error(f"Error in LINE webhook: {e}", exc_info=True)
        return jsonify({"status": "ok", "error": str(e)}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
