def validate_tool_decision(decision):
    if not isinstance(decision, dict):
        raise ValueError("Decision must be a dictionary")

    tool_name = decision.get("tool_name")
    arguments = decision.get("arguments")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a dictionary")

    if tool_name == "calculator":
        required = {"a", "operation", "b"}

        if set(arguments.keys()) != required:
            raise ValueError("Invalid calculator arguments")

        if arguments["operation"] not in {
            "add", "subtract", "multiply", "divide"
        }:
            raise ValueError("Unsupported calculator operation")

        for key in ("a", "b"):
            if isinstance(arguments[key], bool) or not isinstance(
                arguments[key], (int, float)
            ):
                raise ValueError(f"{key} must be a number")

        if arguments["operation"] == "divide" and arguments["b"] == 0:
            raise ValueError("Cannot divide by zero")

    elif tool_name == "datetime":
        if arguments:
            raise ValueError("Datetime tool takes no arguments")

    else:
        raise ValueError(f"Unknown tool: {tool_name}")

    return True
