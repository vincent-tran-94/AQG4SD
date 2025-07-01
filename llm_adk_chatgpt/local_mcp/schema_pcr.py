# -*- coding: utf-8 -*-
"""
Created on Tue May  6 15:06:27 2025

@author: gael.kamdem.de.teyou
"""

def get_schema():
    schema = {
  "data": {
    "__schema": {
      "types": [
        {
          "name": "Query",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "providers",
              "description": "CloudProvider list"
            },
            {
              "name": "zones",
              "description": "Zone list"
            },
            {
              "name": "flavors",
              "description": "Flavor list"
            },
            {
              "name": "flavor_prices",
              "description": "FlavorPrice list"
            },
            {
              "name": "object_storage_prices",
              "description": "ObjectStoragePrice list"
            },
            {
              "name": "compute_internet_traffic_prices",
              "description": "ComputeInternetTrafficPrice list"
            },
            {
              "name": "compute_interzone_traffic_prices",
              "description": "ComputeInterZoneTrafficPrice list"
            }
          ]
        },
        {
          "name": "CloudProviderType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {   
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "slug",
              "description": None
            },
            {
              "name": "color",
              "description": None
            },
            {
              "name": "url",
              "description": None
            },
            {
              "name": "zones",
              "description": None
            }
          ]
        },
        {
          "name": "String",
          "kind": "SCALAR",
          "description": "The `String` scalar type represents textual data, represented as UTF-8 character sequences. The String type is most often used by GraphQL to represent free-form human-readable text.",
          "fields": None
        },
        {
          "name": "ProviderZoneType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "region",
              "description": None
            },
            {
              "name": "subregion",
              "description": None
            },
            {
              "name": "location",
              "description": None
            },
            {
              "name": "country",
              "description": None
            },
            {
              "name": "lat",
              "description": None
            },
            {
              "name": "lng",
              "description": None
            }
          ]
        },
        {
          "name": "Float",
          "kind": "SCALAR",
          "description": "The `Float` scalar type represents signed double-precision fractional values as specified by [IEEE 754](https://en.wikipedia.org/wiki/IEEE_floating_point).",
          "fields": None
        },
        {
          "name": "Subregion",
          "kind": "ENUM",
          "description": None,
          "fields": None
        },
        {
          "name": "ID",
          "kind": "SCALAR",
          "description": "The `ID` scalar type represents a unique identifier, often used to refetch an object or as key for a cache. The ID type appears in a JSON response as a String; however, it is not intended to be human-readable. When expected as an input type, any string (such as `\"4\"`) or integer (such as `4`) input value will be accepted as an ID.",
          "fields": None
        },
        {
          "name": "Int",
          "kind": "SCALAR",
          "description": "The `Int` scalar type represents non-fractional signed whole numeric values. Int can represent values between -(2^31) and 2^31 - 1.",
          "fields": None
        },
        {
          "name": "ZoneType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "provider",
              "description": None
            },
            {
              "name": "region",
              "description": None
            },
            {
              "name": "subregion",
              "description": None
            },
            {
              "name": "location",
              "description": None
            },
            {
              "name": "country",
              "description": None
            },
            {
              "name": "lat",
              "description": None
            },
            {
              "name": "lng",
              "description": None
            }
          ]
        },
        {
          "name": "CoreZoneRegionChoices",
          "kind": "ENUM",
          "description": "An enumeration.",
          "fields": None
        },
        {
          "name": "CoreZoneSubregionChoices",
          "kind": "ENUM",
          "description": "An enumeration.",
          "fields": None
        },
        {
          "name": "CoreZoneCountryChoices",
          "kind": "ENUM",
          "description": "An enumeration.",
          "fields": None
        },
        {
          "name": "FlavorType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": "Model of VM at cloud provider"
            },
            {
              "name": "slug",
              "description": None
            },
            {
              "name": "provider",
              "description": None
            },
            {
              "name": "serie",
              "description": None
            },
            {
              "name": "gpu_specs",
              "description": None
            },
            {
              "name": "is_deprecated",
              "description": None
            },
            {
              "name": "cpu_number",
              "description": "vCPU number"
            },
            {
              "name": "arch",
              "description": None
            },
            {
              "name": "ram",
              "description": "In MB"
            },
            {
              "name": "root_volume_type",
              "description": None
            },
            {
              "name": "root_volume_size",
              "description": None
            },
            {
              "name": "extra_volume_type",
              "description": None
            },
            {
              "name": "extra_volume_size",
              "description": None
            },
            {
              "name": "extra_volume_number",
              "description": None
            },
            {
              "name": "extra_volume2_type",
              "description": None
            },
            {
              "name": "extra_volume2_size",
              "description": None
            },
            {
              "name": "extra_volume2_number",
              "description": None
            },
            {
              "name": "gpu_number",
              "description": "GPU number"
            },
            {
              "name": "gpu_model",
              "description": None
            },
            {
              "name": "max_bandwidth",
              "description": "In Mbps"
            },
            {
              "name": "included_traffic",
              "description": "In GB"
            },
            {
              "name": "zones",
              "description": None
            },
            {
              "name": "cpu_specs",
              "description": None
            },
            {
              "name": "last_price",
              "description": None
            },
            {
              "name": "currency",
              "description": None
            }
          ]
        },
        {
          "name": "FlavorSerieType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "category",
              "description": None
            },
            {
              "name": "is_deprecated",
              "description": None
            }
          ]
        },
        {
          "name": "Boolean",
          "kind": "SCALAR",
          "description": "The `Boolean` scalar type represents `true` or `false`.",
          "fields": None
        },
        {
          "name": "GpuSpecType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "product_name",
              "description": None
            }
          ]
        },
        {
          "name": "FlavorVolumeType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "physical_type",
              "description": None
            },
            {
              "name": "slug",
              "description": None
            },
            {
              "name": "max_iops",
              "description": None
            },
            {
              "name": "max_bandwidth",
              "description": None
            },
            {
              "name": "max_size",
              "description": None
            }
          ]
        },
        {
          "name": "FlavorZoneType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "region",
              "description": None
            },
            {
              "name": "subregion",
              "description": None
            },
            {
              "name": "location",
              "description": None
            },
            {
              "name": "country",
              "description": None
            },
            {
              "name": "lat",
              "description": None
            },
            {
              "name": "lng",
              "description": None
            }
          ]
        },
        {
          "name": "CpuSpecType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "model_name",
              "description": None
            },
            {
              "name": "sockets",
              "description": None
            },
            {
              "name": "cpus",
              "description": None
            },
            {
              "name": "cores",
              "description": None
            },
            {
              "name": "threads",
              "description": None
            },
            {
              "name": "frequency_min",
              "description": None
            },
            {
              "name": "frequency_max",
              "description": None
            },
            {
              "name": "bogomips",
              "description": None
            },
            {
              "name": "l1d_cache",
              "description": None
            },
            {
              "name": "l1i_cache",
              "description": None
            },
            {
              "name": "l2_cache",
              "description": None
            },
            {
              "name": "l3_cache",
              "description": None
            },
            {
              "name": "hypervisor",
              "description": None
            }
          ]
        },
        {
          "name": "Decimal",
          "kind": "SCALAR",
          "description": "The `Decimal` scalar type represents a python Decimal.",
          "fields": None
        },
        {
          "name": "FlavorPriceType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "zone",
              "description": None
            },
            {
              "name": "flavor",
              "description": None
            },
            {
              "name": "currency",
              "description": None
            },
            {
              "name": "hourly",
              "description": None
            },
            {
              "name": "monthly",
              "description": None
            },
            {
              "name": "yearly1_parupfront",
              "description": None
            },
            {
              "name": "yearly1_parupfront_fee",
              "description": None
            },
            {
              "name": "yearly1_noupfront",
              "description": None
            },
            {
              "name": "yearly1_noupfront_fee",
              "description": None
            },
            {
              "name": "yearly1_allupfront",
              "description": None
            },
            {
              "name": "yearly1_allupfront_fee",
              "description": None
            },
            {
              "name": "yearly2_noupfront",
              "description": None
            },
            {
              "name": "yearly2_noupfront_fee",
              "description": None
            },
            {
              "name": "yearly2_parupfront",
              "description": None
            },
            {
              "name": "yearly2_parupfront_fee",
              "description": None
            },
            {
              "name": "yearly2_allupfront",
              "description": None
            },
            {
              "name": "yearly2_allupfront_fee",
              "description": None
            },
            {
              "name": "yearly3_noupfront",
              "description": None
            },
            {
              "name": "yearly3_noupfront_fee",
              "description": None
            },
            {
              "name": "yearly3_parupfront",
              "description": None
            },
            {
              "name": "yearly3_parupfront_fee",
              "description": None
            },
            {
              "name": "yearly3_allupfront",
              "description": None
            },
            {
              "name": "yearly3_allupfront_fee",
              "description": None
            },
            {
              "name": "license",
              "description": None
            },
            {
              "name": "target_rate",
              "description": None
            }
          ]
        },
        {
          "name": "MoneyField",
          "kind": "SCALAR",
          "description": None,
          "fields": None
        },
        {
          "name": "ObjectStoragePriceType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "object_storage",
              "description": None
            },
            {
              "name": "storage_class",
              "description": None
            },
            {
              "name": "zone",
              "description": None
            },
            {
              "name": "currency",
              "description": None
            },
            {
              "name": "storage_gte0",
              "description": None
            },
            {
              "name": "storage_gte5",
              "description": None
            },
            {
              "name": "storage_gte10",
              "description": None
            },
            {
              "name": "storage_gte15",
              "description": None
            },
            {
              "name": "storage_gte25",
              "description": None
            },
            {
              "name": "storage_gte75",
              "description": None
            },
            {
              "name": "storage_gte50",
              "description": None
            },
            {
              "name": "storage_gte150",
              "description": None
            },
            {
              "name": "storage_gte250",
              "description": None
            },
            {
              "name": "storage_gte1k",
              "description": None
            },
            {
              "name": "storage_gte2k",
              "description": None
            },
            {
              "name": "storage_gte5k",
              "description": None
            },
            {
              "name": "storage_gte10k",
              "description": None
            },
            {
              "name": "storage_gte15k",
              "description": None
            },
            {
              "name": "storage_gte50k",
              "description": None
            },
            {
              "name": "storage_gte100k",
              "description": None
            },
            {
              "name": "storage_gte450k",
              "description": None
            },
            {
              "name": "storage_gte500k",
              "description": None
            },
            {
              "name": "storage_gte1m",
              "description": None
            },
            {
              "name": "storage_gte2m",
              "description": None
            },
            {
              "name": "storage_gte5m",
              "description": None
            },
            {
              "name": "storage_gte10m",
              "description": None
            },
            {
              "name": "request_get",
              "description": None
            },
            {
              "name": "request_put",
              "description": None
            },
            {
              "name": "request_post",
              "description": "/10000/month"
            },
            {
              "name": "request_patch",
              "description": None
            },
            {
              "name": "request_copy",
              "description": None
            },
            {
              "name": "traffic_out_gte0",
              "description": None
            },
            {
              "name": "traffic_out_gte1",
              "description": None
            },
            {
              "name": "traffic_out_gte5",
              "description": None
            },
            {
              "name": "traffic_out_gte15",
              "description": None
            },
            {
              "name": "traffic_out_gte75",
              "description": None
            },
            {
              "name": "traffic_out_gte100",
              "description": None
            },
            {
              "name": "traffic_out_gte200",
              "description": "/GB/month"
            },
            {
              "name": "traffic_out_gte250",
              "description": None
            },
            {
              "name": "traffic_out_gte1k",
              "description": None
            },
            {
              "name": "traffic_out_gte2k",
              "description": "/GB/month"
            },
            {
              "name": "traffic_out_gte10k",
              "description": None
            },
            {
              "name": "traffic_out_gte40k",
              "description": None
            },
            {
              "name": "traffic_out_gte50k",
              "description": None
            },
            {
              "name": "traffic_out_gte100k",
              "description": None
            },
            {
              "name": "traffic_out_gte150k",
              "description": None
            },
            {
              "name": "traffic_out_gte350k",
              "description": None
            },
            {
              "name": "traffic_out_gte500k",
              "description": None
            },
            {
              "name": "traffic_out_gte1m",
              "description": None
            },
            {
              "name": "traffic_out_gte5m",
              "description": None
            },
            {
              "name": "target_rate",
              "description": None
            }
          ]
        },
        {
          "name": "ObjectStorageClassType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            }
          ]
        },
        {
          "name": "StorageClassType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "slug",
              "description": None
            },
            {
              "name": "provider",
              "description": None
            },
            {
              "name": "storage",
              "description": None
            }
          ]
        },
        {
          "name": "ComputeInternetTrafficPriceType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "service",
              "description": None
            },
            {
              "name": "src_zone",
              "description": None
            },
            {
              "name": "dst_location",
              "description": None
            },
            {
              "name": "traffic_in",
              "description": None
            },
            {
              "name": "traffic_out_gte0",
              "description": None
            },
            {
              "name": "traffic_out_gte1",
              "description": None
            },
            {
              "name": "traffic_out_gte5",
              "description": None
            },
            {
              "name": "traffic_out_gte100",
              "description": None
            },
            {
              "name": "traffic_out_gte200",
              "description": None
            },
            {
              "name": "traffic_out_gte1k",
              "description": None
            },
            {
              "name": "traffic_out_gte10k",
              "description": None
            },
            {
              "name": "traffic_out_gte40k",
              "description": None
            },
            {
              "name": "traffic_out_gte100k",
              "description": None
            },
            {
              "name": "traffic_out_gte150k",
              "description": None
            },
            {
              "name": "traffic_out_gte350k",
              "description": None
            },
            {
              "name": "traffic_out_gte500k",
              "description": None
            },
            {
              "name": "traffic_out_gte20k",
              "description": None
            }
          ]
        },
        {
          "name": "ComputeInternetTrafficPriceComputeServiceType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "short_name",
              "description": None
            },
            {
              "name": "slug",
              "description": None
            }
          ]
        },
        {
          "name": "PricingComputeInternetTrafficPriceDstLocationChoices",
          "kind": "ENUM",
          "description": "An enumeration.",
          "fields": None
        },
        {
          "name": "ComputeInterZoneTrafficPriceType",
          "kind": "OBJECT",
          "description": None,
          "fields": [
            {
              "name": "service",
              "description": None
            },
            {
              "name": "src_zone",
              "description": None
            },
            {
              "name": "dst_zone",
              "description": None
            },
            {
              "name": "traffic_in",
              "description": None
            },
            {
              "name": "traffic_out",
              "description": None
            }
          ]
        },
        {
          "name": "__Schema",
          "kind": "OBJECT",
          "description": "A GraphQL Schema defines the capabilities of a GraphQL server. It exposes all available types and directives on the server, as well as the entry points for query, mutation, and subscription operations.",
          "fields": [
            {
              "name": "description",
              "description": None
            },
            {
              "name": "types",
              "description": "A list of all types supported by this server."
            },
            {
              "name": "queryType",
              "description": "The type that query operations will be rooted at."
            },
            {
              "name": "mutationType",
              "description": "If this server supports mutation, the type that mutation operations will be rooted at."
            },
            {
              "name": "subscriptionType",
              "description": "If this server support subscription, the type that subscription operations will be rooted at."
            },
            {
              "name": "directives",
              "description": "A list of all directives supported by this server."
            }
          ]
        },
        {
          "name": "__Type",
          "kind": "OBJECT",
          "description": "The fundamental unit of any GraphQL Schema is the type. There are many kinds of types in GraphQL as represented by the `__TypeKind` enum.\n\nDepending on the kind of a type, certain fields describe information about that type. Scalar types provide no information beyond a name, description and optional `specifiedByURL`, while Enum types provide their values. Object and Interface types provide the fields they describe. Abstract types, Union and Interface, provide the Object types possible at runtime. List and NonNone types compose other types.",
          "fields": [
            {
              "name": "kind",
              "description": None
            },
            {
              "name": "name",
              "description": None
            },
            {
              "name": "description",
              "description": None
            },
            {
              "name": "specifiedByURL",
              "description": None
            },
            {
              "name": "fields",
              "description": None
            },
            {
              "name": "interfaces",
              "description": None
            },
            {
              "name": "possibleTypes",
              "description": None
            },
            {
              "name": "enumValues",
              "description": None
            },
            {
              "name": "inputFields",
              "description": None
            },
            {
              "name": "ofType",
              "description": None
            }
          ]
        },
        {
          "name": "__TypeKind",
          "kind": "ENUM",
          "description": "An enum describing what kind of type a given `__Type` is.",
          "fields": None
        },
        {
          "name": "__Field",
          "kind": "OBJECT",
          "description": "Object and Interface types are described by a list of Fields, each of which has a name, potentially a list of arguments, and a return type.",
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "description",
              "description": None
            },
            {
              "name": "args",
              "description": None
            },
            {
              "name": "type",
              "description": None
            },
            {
              "name": "isDeprecated",
              "description": None
            },
            {
              "name": "deprecationReason",
              "description": None
            }
          ]
        },
        {
          "name": "__InputValue",
          "kind": "OBJECT",
          "description": "Arguments provided to Fields or Directives and the input fields of an InputObject are represented as Input Values which describe their type and optionally a default value.",
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "description",
              "description": None
            },
            {
              "name": "type",
              "description": None
            },
            {
              "name": "defaultValue",
              "description": "A GraphQL-formatted string representing the default value for this input value."
            },
            {
              "name": "isDeprecated",
              "description": None
            },
            {
              "name": "deprecationReason",
              "description": None
            }
          ]
        },
        {
          "name": "__EnumValue",
          "kind": "OBJECT",
          "description": "One possible value for a given Enum. Enum values are unique values, not a placeholder for a string or numeric value. However an Enum value is returned in a JSON response as a string.",
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "description",
              "description": None
            },
            {
              "name": "isDeprecated",
              "description": None
            },
            {
              "name": "deprecationReason",
              "description": None
            }
          ]
        },
        {
          "name": "__Directive",
          "kind": "OBJECT",
          "description": "A Directive provides a way to describe alternate runtime execution and type validation behavior in a GraphQL document.\n\nIn some cases, you need to provide options to alter GraphQL's execution behavior in ways field arguments will not suffice, such as conditionally including or skipping a field. Directives provide this by describing additional information to the executor.",
          "fields": [
            {
              "name": "name",
              "description": None
            },
            {
              "name": "description",
              "description": None
            },
            {
              "name": "isRepeatable",
              "description": None
            },
            {
              "name": "locations",
              "description": None
            },
            {
              "name": "args",
              "description": None
            }
          ]
        },
        {
          "name": "__DirectiveLocation",
          "kind": "ENUM",
          "description": "A Directive can be adjacent to many parts of the GraphQL language, a __DirectiveLocation describes one such possible adjacencies.",
          "fields": None
        }
      ]
    }
  }
}
    
    return schema