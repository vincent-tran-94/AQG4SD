from graphql import build_schema, print_schema

sdl = """
type Query {
  products(filter: EC2ProductFilterInput): [EC2ProductType]
  prices(filter: EC2PriceFilterInput): [EC2PriceType]
}


input EC2ProductFilterInput {
  vendorName: String
  region: String
  attributeFilters: [EC2AttributeTypeInput]
}

input EC2PriceFilterInput {
  unit: String
  description: String
  purchaseOption: String
  termPurchaseOption: String
  termLength: String
  termOfferingClass: String
}


type EC2ProductType {
  vendorName: String
  service: String
  productFamily: String
  region: String
  attributes: [EC2AttributeTypeOutput]
  prices: [EC2PriceType]
}

input EC2AttributeTypeInput {
  key: String
  value: String
}

type EC2AttributeTypeOutput {
  key: String
  value: String
}


type EC2PriceType {
  USD: String
  unit: String
  description: String
  purchaseOption: String
  termPurchaseOption: String
  termLength: String
  termOfferingClass: String
}
"""


schema = build_schema(sdl)
#Verifie si le schema arrive à bien valider pour pouvoir générer les requêtes graphql 
display_schema = print_schema(schema)
#print(display_schema)

