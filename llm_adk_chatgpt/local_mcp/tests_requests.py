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


"""
LISTE DES ERREURS RENCONTRES APRES CHAQUE REQUETE ENVOYEE par l'utilisateur

Erreur d'envoir au client pour des réponses trop grandes si on envoie des résultats trop grandes:

litellm.exceptions.ContextWindowExceededError: litellm.ContextWindowExceededError: 
litellm.BadRequestError: ContextWindowExceededError: OpenAIException - This model's 
maximum context length is 128000 tokens. However, your messages resulted in 208896 tokens (208859 in the messages, 37 in the functions). 
Please reduce the length of the messages or functions.

Solution: Stocker dans une liste et prendre le prix le moins cher pour chaque exécution de requête

2025-06-24 15:16:21,378 - INFO - envs.py:47 - Loaded .env file for local_mcp at /home/vincenttran/vincent-tran/llm_adk_chatgpt/local_mcp/.env
2025-06-24 15:16:21,380 - INFO - envs.py:47 - Loaded .env file for local_mcp at /home/vincenttran/vincent-tran/llm_adk_chatgpt/local_mcp/.env
2025-06-24 15:16:23,788 - INFO - _client.py:1025 - HTTP Request: GET https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json "HTTP/1.1 200 OK"
2025-06-24 15:16:25,375 - ERROR - fast_api.py:788 - Error in event_generator: 'pydantic_core._pydantic_core.ValidationError' object has no attribute 'msg'
Traceback (most recent call last):
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/utils/agent_loader.py", line 53, in _load_from_module_or_package
    module_candidate = importlib.import_module(agent_name)
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/importlib/__init__.py", line 90, in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<frozen importlib._bootstrap>", line 1387, in _gcd_import
  File "<frozen importlib._bootstrap>", line 1360, in _find_and_load
  File "<frozen importlib._bootstrap>", line 1331, in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 935, in _load_unlocked
  File "<frozen importlib._bootstrap_external>", line 995, in exec_module
  File "<frozen importlib._bootstrap>", line 488, in _call_with_frames_removed
  File "/home/vincenttran/vincent-tran/llm_adk_chatgpt/local_mcp/__init__.py", line 1, in <module>
    from . import agent
  File "/home/vincenttran/vincent-tran/llm_adk_chatgpt/local_mcp/agent.py", line 77, in <module>
    connection_params=StdioServerParameters(
                      ^^^^^^^^^^^^^^^^^^^^^^
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/pydantic/main.py", line 253, in __init__
    validated_self = self.__pydantic_validator__.validate_python(data, self_instance=self)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
pydantic_core._pydantic_core.ValidationError: 1 validation error for StdioServerParameters
command
  Field required [type=missing, input_value={'url': 'python3', 'args'...er_infracost_stdio.py']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.11/v/missing

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/fast_api.py", line 776, in event_generator
    runner = await _get_runner_async(req.app_name)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/fast_api.py", line 925, in _get_runner_async
    root_agent = agent_loader.load_agent(app_name)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/utils/agent_loader.py", line 151, in load_agent
    agent = self._perform_load(agent_name)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/utils/agent_loader.py", line 129, in _perform_load
    if root_agent := self._load_from_module_or_package(agent_name):
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/vincenttran/vincent-tran/venv/lib/python3.12/site-packages/google/adk/cli/utils/agent_loader.py", line 79, in _load_from_module_or_package
    e.msg = f"Fail to load '{agent_name}' module. " + e.msg
                                                      ^^^^^
AttributeError: 'pydantic_core._pydantic_core.ValidationError' object has no attribute 'msg'
"""