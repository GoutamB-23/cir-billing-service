from fastapi import FastAPI
from pydantic import BaseModel
from db import get_connection

app = FastAPI(title="billing-service")


# ---------- Request model ----------
class ChargeRequest(BaseModel):
    """The JSON shape that checkout-api sends when it calls /charge."""
    order_id: int
    amount: int       # in CENTS (e.g., 5000 = $50.00) -- DO NOT change this contract


class ChargeResponse(BaseModel):
    """The JSON shape billing returns."""
    transaction_id: int
    status: str
    amount: int


# ---------- The charge() function (SAFE version -- has the fix) ----------
def charge(order_id: int, amount: int) -> dict:
    """
    Record a charge against an order.
    Uses try/except/finally to GUARANTEE the connection is always closed,
    even if something fails mid-way. This is the INC-402 fix.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO billing_transactions (order_id, amount, status) VALUES (?, ?, ?)",
            (order_id, amount, "success"),
        )
        conn.commit()
        return {
            "transaction_id": cursor.lastrowid,
            "charge": "success",
            "amount": amount,
        }
    except Exception as e:
        # If anything failed, roll back the write so we don't leave half-data
        conn.rollback()
        raise e
    finally:
        # ALWAYS runs -- whether success or failure.
        # This is the INC-402 fix: the connection can never leak.
        conn.close()


# ---------- The endpoint ----------
@app.post("/charge")
def charge_endpoint(request: ChargeRequest):
    """POST /charge -- called by checkout-api over HTTP."""
    result = charge(order_id=request.order_id, amount=request.amount)
    return ChargeResponse(
        transaction_id=result["transaction_id"],
        status=result["charge"],
        amount=result["amount"],
    )


@app.get("/health")
def health():
    return {"service": "billing-service", "status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)