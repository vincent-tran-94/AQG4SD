def get_schema():
    schema = {
        "data": {
            "__schema": {
                "types": [
                    {
                        "name": "Query",
                        "kind": "OBJECT",
                        "fields": [
                            {"name": "products", "description": "Product list"}
                        ]
                    },
                    {
                        "name": "ProductType",
                        "kind": "OBJECT",
                        "fields": [
                            {"name": "vendorName", "description": "Always in lowercase"},
                            {"name": "service", "description": None},
                            {"name": "productFamily", "description": None},
                            {"name": "region", "description": "Geographic main region code"},
                            {"name": "attributeFilters", "description": "Key-value pairs inputs of product attributes"},
                            {"name": "attributes", "description": "Key-value pairs outputs of product attributes"},
                            {"name": "prices", "description": "Pricing details"}
                        ]
                    }
                ]
            }
        }
    }
    return schema
