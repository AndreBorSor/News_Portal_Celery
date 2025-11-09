from django import template
import re

register = template.Library()

# список неприличных слов
BAD_WORDS = [
    'дурак', 'идиот', 'тупой', 'черт', 'глупый',
    'балда', 'осёл', 'сволочь', 'мразь', 'урод', 'жопа'
]

@register.filter(name='censor')
def censor(value):

    if not isinstance(value, str):
        return value

    def replace_word(word):
        clean_word = re.sub(r'[^\wа-яА-ЯёЁ]', '', word).lower()
        if clean_word in BAD_WORDS:
            return '*' * len(word)
        return word

    words = re.split(r'(\W+)', value)
    censored_text = ''.join(replace_word(w) for w in words)
    return censored_text