import language_tool_python
tool = language_tool_python.LanguageTool('en-US')

def check_grammar(content):
    matches = tool.check(content)
    corrected_content = tool.correct(content)
    suggestions=[]
    print(corrected_content)
    for match in matches:
        suggestions.append({
            "message": match.message,
            "replacements": match.replacements
        })

    return corrected_content, suggestions

