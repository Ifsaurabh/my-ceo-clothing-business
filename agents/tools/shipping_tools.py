import requests
import os
from dotenv import load_dotenv

load_dotenv()

SHIPROCKET_BASE_URL = "https://apiv2.shiprocket.in/v1/external"

def get_shiprocket_token():
    """
    Authenticates with Shiprocket using the API user's email/password and returns a Bearer token, valid for 240 hours(10 days).
    """
    response = requests.post(
        f"{SHIPROCKET_BASE_URL}/auth/login",
        json={"email": os.getenv("SHIPROCKET_EMAIL"), "password": os.getenv("SHIPROCKET_PASSWORD")}
    )
    response.raise_for_status()
    data = response.json()
    return data["token"]

# -----------------------------------------------------------------------------------

def fetch_shipping_rates(pickup_pincode:str, delivery_pincode:str, weight_kg: float, cod: bool = False) -> list:
    """
    Fetches available courier options and rates for a shipment between two 
    pincodes. Read-only — never books anything.
    """
    token = get_shiprocket_token()
    
    response = requests.get(
        f"{SHIPROCKET_BASE_URL}/courier/serviceability/",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "pickup_postcode": pickup_pincode,
            "delivery_postcode": delivery_pincode,
            "weight": weight_kg,
            "cod": 1 if cod else 0
        }
    )
    response.raise_for_status()
    data = response.json()
    
    couriers = data.get("data", {}).get("available_courier_companies", [])
    return [{
        "courier_name": c.get("courier_name"),
        "rate": c.get("rate"),
        "estimated_deivery_days": c.get("estimated_delivery_days"),
        "cod_available": c.get("cod") == 1
    } for c in couriers]

# ------------------------------------------------------------------------------

def get_tracking_status(awb_code:str) -> dict:
    """
    Gets the tracking status of any shipment using its AWB code.
    Read-only - safe to call anytime.
    """
    token = get_shiprocket_token()
    
    response = requests.get(
        f"{SHIPROCKET_BASE_URL}/courier/track/awb/{awb_code}",
        headers={"Authorization": f"Bearer {token}"},
    ) 
    response.raise_for_status()
    data = response.json()
    tracking_status= data.get("tracking_data", {}).get("shipment_status", None)
    return [{
        "awb_number": awb_code,
        "tracking_status": tracking_status
    }]
    
    
# -----------------------------------------------------------------------------------

def book_shipment(*args, **kwargs):
    """
    INTENTIONALLY NOT IMPLEMENTED.
    Per the Shipping Agent's spec: booking must only happen after explicit 
    owner approval — never auto-executed by agent reasoning. This function 
    exists as a placeholder so the Shipping Agent's tool list stays complete, 
    but calling it raises an error until real owner-approval wiring is built.
    """
    raise NotImplementedError(
       "book_shipment() is intentionally disabled. Booking requires explicit "
        "owner approval — build the approval flow before enabling this." 
    )
    