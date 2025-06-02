def get_schema_ec2():
    schema = {
        "data": {
            "__schema": {
                "types": [
                    {
                        "name": "Query",
                        "kind": "OBJECT",
                        "fields": [
                            {
                                "name": "products",
                                "description": "EC2 Product list"
                            }
                        ]
                    },
                    {
                        "name": "EC2ProductType",
                        "kind": "OBJECT",
                        "fields": [
                            {"name": "vendorName", "description": None},
                            {"name": "service", "description": None},
                            {"name": "productFamily", "description": None},
                            {"name": "region", "description": None},
                            {"name": "attributes", "description": "Key-value pairs of product attributes"},
                            {"name": "prices", "description": "Pricing details"}
                        ]
                    },
                    {
                        "name": "EC2AttributeType",
                        "kind": "OBJECT",
                        "fields": [
                            {"name": "key", "description": None},
                            {"name": "value", "description": None}
                        ]
                    },
                    {
                        "name": "EC2PriceType",
                        "kind": "OBJECT",
                        "fields": [
                            {"name": "USD", "description": "Price in USD"},
                            {"name": "unit", "description": "Unit of pricing"},
                            {"name": "description", "description": "Description of the pricing model"},
                            {"name": "purchaseOption", "description": "Purchase option varies between vendors"},
                            {"name": "termPurchaseOption", "description": "Term of the purchase option"}, 
                            {"name": "termLength", "description": "Length of the purchase option"},
                            {"name": "termOfferingClass", "description": "Offering class or type of the terms"},
                        ]
                    },
                    {
                        "name": "String",
                        "kind": "SCALAR",
                        "description": "Text data"
                    }
                ]
            }
        }
    }
    return schema
