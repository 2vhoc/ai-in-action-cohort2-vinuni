import json

def check_inventory(item_name: str) -> str:
    """
    Check the inventory for a specific item.
    Returns JSON string with quantity and weight_kg.
    """
    item_name = item_name.lower().strip()
    inventory_db = {
        "áo thun": {"quantity": 5, "weight_kg": 0.2},
        "quần jean": {"quantity": 0, "weight_kg": 0.5},
    }
    
    # Simple matching
    for key in inventory_db:
        if key in item_name:
            return json.dumps(inventory_db[key])
            
    return json.dumps({"quantity": 0, "weight_kg": 0.0})

def get_item_price(item_name: str) -> str:
    """
    Get the price of a specific item.
    Returns JSON string with price.
    """
    item_name = item_name.lower().strip()
    price_db = {
        "áo thun": 150000.0,
        "quần jean": 300000.0,
    }
    
    for key in price_db:
        if key in item_name:
            return json.dumps({"price": price_db[key]})
            
    return json.dumps({"price": 0.0})

def calculate_shipping(city: str, weight_kg: float) -> str:
    """
    Calculate the shipping cost based on the destination city and total weight.
    Returns JSON string with shipping_cost.
    """
    city = city.lower().strip()
    # Base rates
    if "hà nội" in city or "hanoi" in city or "hn" in city:
        base_rate = 20000.0
    else:
        base_rate = 50000.0
        
    # Additional fee for weight: 5000 VND per kg
    extra_fee = weight_kg * 5000.0
    
    total_shipping = base_rate + extra_fee
    return json.dumps({"shipping_cost": total_shipping})

# Tool configurations for the Agent
retail_tools_config = [
    {
        "name": "check_inventory",
        "description": "Checks the stock quantity and weight of an item. Argument format: {\"item_name\": \"...\"}"
    },
    {
        "name": "get_item_price",
        "description": "Gets the unit price of an item. Argument format: {\"item_name\": \"...\"}"
    },
    {
        "name": "calculate_shipping",
        "description": "Calculates the shipping cost. Argument format: {\"city\": \"...\", \"weight_kg\": ...}"
    }
]
