def format_graphql_query(query: str) -> str:
    """
    Formats a GraphQL string by adding indentations and line breaks for readability.
    This function uses a token-based approach for robust handling of field separation.
    """
    indent_level = 0
    formatted_query = ""

    clean_query = query.strip()
    if clean_query.startswith("['") and clean_query.endswith("']"):
        clean_query = clean_query[2:-2]  
    elif clean_query.startswith("[") and clean_query.endswith("]"):
        clean_query = clean_query[1:-1].strip() 

    clean_query = clean_query.replace('\\n', ' ').replace('\\r', ' ').replace('\\t', ' ').strip()
    clean_query = clean_query.replace(' n {', ' {').replace('} n', '} ').replace('}n', '} ')
    for char in ['{', '}', '(', ')', ',', ':']:
        clean_query = clean_query.replace(char, f' {char} ')
    tokens = [token.strip() for token in clean_query.split() if token.strip()]

    for token in tokens:
        if token == "}":
            indent_level -= 1
            formatted_query = formatted_query.rstrip()
            formatted_query += "\n" + "    " * indent_level + "}"
        elif token == "]":
            formatted_query = formatted_query.rstrip()
            formatted_query += "]"
        elif token == "{":
            if formatted_query and formatted_query[-1] not in [' ', '\n']:
                formatted_query += " "
            formatted_query += "{\n" + "    " * (indent_level + 1)
            indent_level += 1
        elif token == ",":
            formatted_query = formatted_query.rstrip() 
            formatted_query += ",\n" + "    " * indent_level
        elif token == ":":
            formatted_query = formatted_query.rstrip()
            formatted_query += ": " 
        elif token == "[":
             if formatted_query and formatted_query[-1].isalpha():
                 formatted_query += " "
             formatted_query += "["

        else:
            is_after_closing_bracket = formatted_query.endswith("}") or formatted_query.endswith("]")
            
            if is_after_closing_bracket:
                formatted_query += "\n" + "    " * indent_level

            if formatted_query and formatted_query[-1] in ['{', '\n', '[', ' ']:
                 formatted_query += token
            elif formatted_query.endswith(" ") or formatted_query.endswith(":") or formatted_query.endswith("("):
                 formatted_query += token 
            elif formatted_query.endswith(']'):
                 formatted_query += token
            else:
                 formatted_query += "\n" + "    " * indent_level + token
        
    return formatted_query.strip()
