from markdownify import MarkdownConverter

class CustomMarkdownConverter(MarkdownConverter):
    def convert_img(self, el, text, *args, **kwargs):
        alt = el.attrs.get('alt', None) or ''
        src = el.attrs.get('src', None) or ''
        title = el.attrs.get('title', None) or ''
        title_part = ' "%s"' % title.replace('"', r'\"') if title else ''
        
        convert_as_inline = kwargs.get('convert_as_inline', False)
        if len(args) > 0:
            convert_as_inline = args[0]
            
        if (convert_as_inline
                and el.parent.name not in self.options['keep_inline_images_in']):
            return alt

        return '![%s](%s%s)' % (alt, src, title_part)

def to_markdown(html_content: str) -> str:
    """Converts HTML to Markdown preserving essential structures."""
    if not html_content:
        return ""
    
    # Custom options to ensure we keep necessary elements
    options = {
        'heading_style': 'ATX',
        'bullets': '-',
        'code_language': '',
        'keep_inline_images_in': ['a', 'p', 'div']
    }
    
    converter = CustomMarkdownConverter(**options)
    return converter.convert(html_content)
