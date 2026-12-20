"""Add explicit accessible names to static template controls flagged by the audit."""
from html import unescape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'docs' / 'production-audit' / 'evidence' / 'a11y_static_findings.json'
FALLBACKS = {
    'category': 'Kategori', 'topic': 'Konu', 'question_image': 'Soru görseli',
    'explanation': 'Açıklama', 'priority': 'Öncelik', 'due_date': 'Son tarih',
    'title': 'Başlık', 'description': 'Açıklama', 'email': 'E-posta',
    'answer': 'Güvenlik cevabı', 'username': 'Kullanıcı adı', 'password': 'Şifre',
    'name': 'Ad', 'surname': 'Soyad', 'year_of_birth': 'Doğum yılı',
    'class_level': 'Sınıf düzeyi', 'area': 'Alan', 'aim': 'Hedef',
    'security_question': 'Güvenlik sorusu', 'security_answer': 'Güvenlik cevabı',
    'confirm_password': 'Şifre tekrarı', 'image': 'Soru görseli',
    'repeatInterval': 'Tekrar aralığı (gün)', 'theme': 'Tema tercihi',
    'message-input': 'Mesaj', 'eduai-input': 'EduAI mesajı', 'noteContent': 'Soru notu',
    'workDuration': 'Çalışma süresi (dakika)', 'shortBreakDuration': 'Kısa mola (dakika)',
    'longBreakDuration': 'Uzun mola (dakika)',
}


def clean_label(raw):
    raw = re.sub(r'<[^>]*>', ' ', raw)
    raw = re.sub(r'\{%.*?%\}|\{\{.*?\}\}', ' ', raw)
    raw = unescape(raw)
    raw = re.sub(r'\s+', ' ', raw).strip()
    raw = raw.replace('"', '').replace('\\', '')
    return raw[:100]


def main():
    findings = json.loads(REPORT.read_text(encoding='utf-8'))['static_findings']
    by_file = {}
    for issue in findings:
        if issue.get('kind') == 'control' and issue.get('issue') == 'NO_ASSOCIATED_LABEL_OR_ARIA_NAME':
            by_file.setdefault(issue['file'], []).append(issue)
    changed = 0
    for relative, issues in by_file.items():
        path = ROOT / relative
        lines = path.read_text(encoding='utf-8').splitlines(keepends=True)
        for issue in sorted(issues, key=lambda row: row['line'], reverse=True):
            index = issue['line'] - 1
            start = index
            tag_name = issue['control']
            while start >= 0 and not re.search(rf'<{tag_name}\b', lines[start], re.I):
                if index - start > 4:
                    break
                start -= 1
            if start < 0 or not re.search(rf'<{tag_name}\b', lines[start], re.I):
                continue
            end = start
            while end < len(lines) and '>' not in lines[end] and end - start < 8:
                end += 1
            tag = ''.join(lines[start:end + 1])
            if re.search(r'\baria-label\s*=', tag, re.I):
                continue
            placeholder = re.search(r'\bplaceholder\s*=\s*(["\'])(.*?)\1', tag, re.I | re.S)
            if placeholder:
                label = clean_label(placeholder.group(2))
            else:
                label = ''
                for previous in range(start - 1, max(-1, start - 7), -1):
                    if '<label' in lines[previous].lower():
                        label = clean_label(' '.join(lines[previous:start]))
                        break
                if not label:
                    ident = issue.get('name') or issue.get('id') or ''
                    label = FALLBACKS.get(ident, clean_label(ident.replace('_', ' ').replace('-', ' ')).capitalize())
            if not label:
                label = 'Form alanı'
            match = re.search(r'(\s*/?>)', tag)
            if not match:
                continue
            insert_at = match.start()
            tag = tag[:insert_at] + f' aria-label="{label}"' + tag[insert_at:]
            updated = tag.splitlines(keepends=True)
            lines[start:end + 1] = updated
            changed += 1
        path.write_text(''.join(lines), encoding='utf-8', newline='')
    print(f'Added explicit aria-label attributes to {changed} controls across {len(by_file)} templates.')


if __name__ == '__main__':
    main()
