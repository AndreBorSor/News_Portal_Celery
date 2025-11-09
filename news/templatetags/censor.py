
from django import template


register = template.Library()


@register.filter()
def censor(value):
    value1 = (str(value)).split()
    censor_list = []
    censor_list = ['жопа',
                   'дурак',
                   'сволочь',
                   'идиот'
                   ]


    for i, word in enumerate(censor_list):
        for j, word1 in enumerate(value1):
            if word1 == word:
                value1[j] = "*"

    value = ' '.join(value1)
    return str(value)
