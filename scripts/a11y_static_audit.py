"""Conservative static HTML accessibility lint for Flask/Jinja templates."""
from html.parser import HTMLParser
import json
from pathlib import Path


class AuditParser(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.labels = set()
        self.wrapped = set()
        self.controls = []
        self.images = []
        self.links = []
        self.buttons = []
        self.label_stack = 0
        self.named_stack = []
        self.line = 1

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if tag == 'label':
            if attrs.get('for'):
                self.labels.add(attrs['for'])
            self.label_stack += 1
        if tag in {'input', 'select', 'textarea'}:
            typ = (attrs.get('type') or '').lower()
            if not (tag == 'input' and typ in {'hidden', 'submit', 'button', 'reset', 'image'}):
                self.controls.append({'line': line, 'tag': tag, 'id': attrs.get('id'),
                                      'name': attrs.get('name'), 'type': typ,
                                      'named': bool(attrs.get('aria-label') or attrs.get('aria-labelledby') or attrs.get('title')),
                                      'wrapped': self.label_stack > 0})
        if tag == 'img':
            self.images.append({'line': line, 'alt_present': 'alt' in attrs})
        if tag in {'a', 'button'}:
            self.named_stack.append({'tag': tag, 'line': line,
                                     'named': bool(attrs.get('aria-label') or attrs.get('aria-labelledby') or attrs.get('title')),
                                     'text': bool((attrs.get('value') or '').strip())})
        if tag in {'a', 'button'} and attrs.get('aria-hidden') == 'true':
            self.named_stack[-1]['named'] = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        if data.strip():
            for entry in self.named_stack:
                entry['text'] = True

    def handle_endtag(self, tag):
        if tag == 'label' and self.label_stack:
            self.label_stack -= 1
        if tag in {'a', 'button'}:
            for index in range(len(self.named_stack) - 1, -1, -1):
                if self.named_stack[index]['tag'] == tag:
                    item = self.named_stack.pop(index)
                    if not item['named'] and not item['text']:
                        self.links.append({'line': item['line'], 'kind': tag, 'issue': 'NO_ACCESSIBLE_NAME'})
                    break


def main():
    root = Path(__file__).resolve().parents[1]
    files = sorted((root / 'templates').rglob('*.html'))
    all_issues = []
    counts = {'templates': len(files), 'controls': 0, 'images': 0, 'named_links_buttons': 0}
    for path in files:
        parser = AuditParser(path)
        parser.feed(path.read_text(encoding='utf-8', errors='replace'))
        rel = str(path.relative_to(root)).replace('\\', '/')
        counts['controls'] += len(parser.controls)
        counts['images'] += len(parser.images)
        counts['named_links_buttons'] += len(parser.links)
        for control in parser.controls:
            if not control['named'] and not control['wrapped'] and not (control['id'] and control['id'] in parser.labels):
                all_issues.append({'file': rel, 'line': control['line'], 'kind': 'control',
                                   'control': control['tag'], 'name': control['name'],
                                   'issue': 'NO_ASSOCIATED_LABEL_OR_ARIA_NAME'})
        for image in parser.images:
            if not image['alt_present']:
                all_issues.append({'file': rel, 'line': image['line'], 'kind': 'img', 'issue': 'MISSING_ALT_ATTRIBUTE'})
        for issue in parser.links:
            all_issues.append({'file': rel, 'kind': 'interactive', **issue})
    report = {'templates_scanned': counts['templates'], 'interactive_counts': counts,
              'static_findings': all_issues, 'note': 'Static Jinja HTML lint only; not a WCAG conformance or screen-reader test.'}
    out = root / 'docs' / 'production-audit' / 'evidence' / 'a11y_static_findings.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'templates_scanned': counts['templates'], 'controls': counts['controls'],
                      'images': counts['images'], 'findings': len(all_issues),
                      'report': str(out)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
