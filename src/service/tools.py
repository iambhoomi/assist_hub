tools = [
    {
      "type": "function",
      "function": {
        "name": "get_customer_history",
        "description": "Get all tickets raised by a customer",
        "parameters": {
          
          "type": "object",
          "properties": {
            "customer_id": {
              "type": "integer",
              "description": "Customer id"
            }
          },
          "required": ["customer_id"]
        }
      }
    }
  ]