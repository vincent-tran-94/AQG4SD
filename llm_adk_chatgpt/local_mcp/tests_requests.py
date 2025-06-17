"""
Erreur d'envoir au client pour des réponses trop grandes si on envoie des résultats trop grandes:

litellm.exceptions.ContextWindowExceededError: litellm.ContextWindowExceededError: 
litellm.BadRequestError: ContextWindowExceededError: OpenAIException - This model's 
maximum context length is 128000 tokens. However, your messages resulted in 208896 tokens (208859 in the messages, 37 in the functions). 
Please reduce the length of the messages or functions.

Solution: Stocker dans une liste et prendre le prix le moins cher pour chaque exécution de requête
"""

"""
Tests de requêtes possibles:

>>Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM 

Here are the AWS EC2 instances available in Singapore with 1 vCPU and 3.75 GiB RAM running Linux:

AWS EC2 instance (Singapore)

Price/hour: $0.025
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance (Singapore)

Price/hour: $0.028
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance (Singapore)

Price/hour: $0.028
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
Each of these offers a slightly different pricing but the same storage and memory specifications.

>>Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 2,
and memory is between 2 GiB and 4 GiB.

Here are the AWS EC2 instances available in Singapore with Linux OS, vCPUs between 1 and 2, and memory between 2 GiB and 4 GiB:

AWS EC2 instance (Singapore)

Price/hour: $0.025
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance (Singapore)

Price/hour: $0.028
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance (Singapore)

Price/hour: $0.028
Region: ap-southeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance (Singapore)

Price/hour: $0.026
Region: ap-southeast-1
Instance type: c4.large
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), c4.large reserved instance applied
Storage: EBS only
AWS EC2 instance (Singapore)

Price/hour: $0.029
Region: ap-southeast-1
Instance type: c4.large
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), c4.large reserved instance applied
Storage: EBS only
AWS EC2 instance (Singapore)

Price/hour: $0.03
Region: ap-southeast-1
Instance type: c4.large
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), c4.large reserved instance applied
Storage: EBS only
These results cover the available combinations fitting your specified criteria.

>>Retrieve all t3.small instances from AWS provider.

Here are the details for AWS t3.small instances:

AWS EC2 instance (China Northwest)

Price/hour: $0.00126763
Region: cn-northwest-1
Instance type: t3.small
Memory: 2 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), t3.small reserved instance applied
Storage: EBS only
AWS EC2 instance (China Northwest)

Price/hour: $0.00144872
Region: cn-northwest-1
Instance type: t3.small
Memory: 2 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), t3.small reserved instance applied
Storage: EBS only
AWS EC2 instance (China Northwest)

Price/hour: $0.00204771
Region: cn-northwest-1
Instance type: t3.small
Memory: 2 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), t3.small reserved instance applied
Storage: EBS only
These are the available t3.small instances, all located in the China Northwest region.

>> Compare Linux instance plans with 1 VCPU/3.75 GB RAM between Oregon and Tokyo region.

Here is a comparison of the Linux instance plans with 1 vCPU and 3.75 GiB RAM available in the Oregon (US West) and Tokyo areas:

Oregon (US West, us-west-2):

AWS EC2 instance

Price/hour: $0.015
Region: us-west-2
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance

Price/hour: $0.015
Region: us-west-2
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance

Price/hour: $0.0165
Region: us-west-2
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description:
Storage: 1 x 4 SSD
Tokyo (AP Northeast, ap-northeast-1):

AWS EC2 instance

Price/hour: $0.025
Region: ap-northeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance

Price/hour: $0.025
Region: ap-northeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
AWS EC2 instance

Price/hour: $0.028
Region: ap-northeast-1
Instance type: m3.medium
Memory: 3.75 GiB
Operating System: Linux
Description: Linux/UNIX (Amazon VPC), m3.medium reserved instance applied
Storage: 1 x 4 SSD
Oregon offers a slightly lower cost per hour compared to Tokyo for similar instance types in this configuration.


>> Donne-moi les instances AWS les plus économiques avec 1 vCPU, 3.75 Go de RAM et qui utilisent Windows.

Voici les instances AWS avec Windows les plus économiques ayant 1 vCPU et 3,75 Go de RAM :

Instance AWS EC2 (China North)

Prix/heure : $0.0143479
Région : cn-north-1
Type d'instance : m3.medium
Mémoire : 3.75 GiB
Système d'exploitation : Windows
Description : Windows (Amazon VPC), m3.medium reserved instance applied
Stockage : 1 x 4 SSD
Instance AWS EC2 (China North)

Prix/heure : $0.0156016
Région : cn-north-1
Type d'instance : m3.medium
Mémoire : 3.75 GiB
Système d'exploitation : Windows
Description : Windows (Amazon VPC), m3.medium reserved instance applied
Stockage : 1 x 4 SSD
Instance AWS EC2 (China North)

Prix/heure : $0.0160195
Région : cn-north-1
Type d'instance : m3.medium
Mémoire : 3.75 GiB
Système d'exploitation : Windows
Description : Windows (Amazon VPC), m3.medium reserved instance applied
Stockage : 1 x 4 SSD
Ces options sont toutes situées dans la région de la Chine du Nord, avec des prix 
variant légèrement selon le modèle d'instance.
"""
