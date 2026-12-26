import markdown

def convert_to_markdown(note):
   html_content =  markdown.markdown(note.content)

   return html_content