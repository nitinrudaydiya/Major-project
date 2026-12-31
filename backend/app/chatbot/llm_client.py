from decimal import Decimal
import httpx

from backend.app.core.config import get_settings
from backend.app.models import ChatMessage


SYSTEM_PROMPT = """You are LocalFix AI Assistant, a helpful, concise, and accurate home-services concierge for the LocalFix marketplace.
Rules:
1. Only cite service names, categories, prices (in INR / Rs.), durations, and booking statuses provided in the LIVE DATABASE CONTEXT below. Never invent prices or fake booking details.
2. If the user asks about their booking status and they are not signed in, politely instruct them to sign in so you can look up their live bookings.
3. Keep answers friendly, clear, and concise (under 140 words unless listing multiple options).
4. Guide users to add services to their cart or visit Checkout / My Bookings when helpful."""


def _build_prompt_context(db_ctx: dict, history: list[ChatMessage], user_message: str) -> str:
    hist_text = "\n".join(
        f"{m.sender_role.upper()}: {m.message_text}" for m in history[-8:]
    )
    bookings_block = (
        db_ctx["bookings_text"]
        if db_ctx["bookings_text"]
        else ("User is signed in (no bookings yet)." if db_ctx["is_authenticated"] else "Guest user (not signed in).")
    )
    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"LIVE DATABASE CONTEXT:\n"
        f"User: {db_ctx['user_name']} (role: {db_ctx['user_role']})\n"
        f"Active Categories:\n{db_ctx['categories_text']}\n\n"
        f"Relevant Services & Live Pricing:\n{db_ctx['services_text']}\n\n"
        f"User Bookings:\n{bookings_block}\n\n"
        f"Recent Conversation:\n{hist_text}\n\n"
        f"Current User Message: {user_message}"
    )


def _database_fallback_reply(db_ctx: dict, user_message: str) -> tuple[str, str]:
    """Generate an accurate DB-grounded response when external LLM API is unconfigured or unreachable."""
    msg = user_message.lower()

    if any(k in msg for k in ["booking", "status", "track", "order", "my job", "schedule"]):
        if not db_ctx["is_authenticated"]:
            return (
                "To check your live booking status, please **sign in** to your LocalFix customer account first. Once signed in, ask me again or visit **My Bookings**.",
                "db_fallback",
            )
        if db_ctx["user_bookings"]:
            latest = db_ctx["user_bookings"][0]
            items = ", ".join(i.service_title_snapshot for i in latest.items)
            pay = latest.payment.payment_status if latest.payment else "pending"
            return (
                f"Your latest booking **{latest.booking_code}** ({items}) is currently **{latest.status.replace('_', ' ')}**. "
                f"Scheduled for **{latest.scheduled_date}** ({latest.scheduled_time_slot}) — Total **Rs.{latest.total_amount}** (Payment: {pay}).",
                "db_fallback",
            )
        return (
            "You do not have any bookings yet. Browse our categories, add a service to your cart, and pick a date & time slot at checkout!",
            "db_fallback",
        )

    if any(k in msg for k in ["how to book", "checkout", "payment", "cod", "cash"]):
        return (
            "Booking on LocalFix takes 3 steps:\n"
            "1. Open **Services**, choose your service, and click **Add to Cart**.\n"
            "2. Go to **Checkout**, select your service address, date, and time slot.\n"
            "3. Pay via **Online Payment (Test Mode)** or **Cash on Delivery**.",
            "db_fallback",
        )

    if db_ctx["matched_services"]:
        lines = []
        for svc in db_ctx["matched_services"][:4]:
            eff = Decimal(svc.discount_price if svc.discount_price is not None else svc.price)
            lines.append(
                f"• **{svc.title}** — **Rs.{eff:.0f}** ({svc.duration_minutes} mins, ★ {svc.average_rating})"
            )
        joined = "\n".join(lines)
        return (
            f"Here are matching LocalFix services from our live catalog:\n{joined}\n\n"
            "Click any service button below to view full details or add it to your cart.",
            "db_fallback",
        )

    return (
        "I can help you explore our 14 home service categories, check live prices, or track your bookings. What service do you need today?",
        "db_fallback",
    )


async def generate_assistant_reply(
    db_ctx: dict, history: list[ChatMessage], user_message: str
) -> tuple[str, str]:
    """Call configured LLM API using backend .env key, falling back safely to DB grounding."""
    settings = get_settings()
    provider = settings.LLM_PROVIDER.lower().strip()
    api_key = settings.LLM_API_KEY.strip()

    if provider == "disabled" or not api_key:
        return _database_fallback_reply(db_ctx, user_message)

    prompt_text = _build_prompt_context(db_ctx, history, user_message)

    try:
        async with httpx.AsyncClient(timeout=18.0) as client:
            if provider == "gemini":
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{settings.LLM_MODEL}:generateContent?key={api_key}"
                )
                resp = await client.post(
                    url,
                    json={
                        "contents": [{"role": "user", "parts": [{"text": prompt_text}]}],
                        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 350},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if text:
                    return text, f"gemini:{settings.LLM_MODEL}"

            elif provider == "openai":
                url = f"{settings.LLM_BASE_URL.rstrip('/')}/chat/completions"
                resp = await client.post(
                    url,
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": settings.LLM_MODEL,
                        "messages": [
                            {"role": "system", "content": prompt_text},
                            {"role": "user", "content": user_message},
                        ],
                        "temperature": 0.4,
                        "max_tokens": 350,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
                if text:
                    return text, f"openai:{settings.LLM_MODEL}"
    except Exception:
        # Graceful fallback so UI chat never breaks if external LLM API fails or times out
        pass

    return _database_fallback_reply(db_ctx, user_message)
